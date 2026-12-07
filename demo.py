"""A short, local-only guided tour of ScamSpotter."""

import html
import base64
from functools import lru_cache
import logging
import re
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from model import warm_model
from result_view import analyze_message, render_result

AUDIO_DIR = Path(__file__).parent / "assets" / "audio"
RESULTS_FILE = Path(__file__).parent / "eval" / "RESULTS.md"
VOICE = "en-GB-SoniaNeural"
LOGGER = logging.getLogger(__name__)

WHATS_NEW_TITLE = "✨ What's new in this version?"


def whats_new_markdown() -> str:
    """Explain the current update relative to the STEM2Connect version."""
    return (
        "Compared with the earlier **STEM2Connect** build:\n\n"
        "- **Evaluation evidence:** added a reproducible runner and a 70-message "
        "combined held-out set. Frozen rules produced precision **0.826**, recall "
        "**0.760**, and F1 **0.792**.\n"
        "- **Rule coverage:** added polite Hinglish request forms and electricity or "
        "bijli department impersonation patterns.\n"
        "- **Failure analysis:** documented all 20 combined-set errors, including a "
        "genuine electricity bill rated High.\n"
        "- **Guided demo:** now closes with the combined results, a known failure, "
        "and the evaluation limits.\n"
        "- **Narration:** fixed playback on Streamlit 1.67 and changed the voice to "
        "`en-GB-SoniaNeural`.\n\n"
        "**Unchanged:** the saved classifier and its 400-message training data. The "
        "development-set improvement did not transfer to the held-out set."
    )

# Keep these scenes as editable data so the demo story can be changed easily.
SCENES = [
    {
        "caption": "What's new: evaluation evidence, failure analysis, rule updates, and Sonia narration.",
        "narration": (
            "Welcome to ScamSpotter. What's new in this version? A visible update "
            "summary, a seventy-message combined held-out evaluation, documented "
            "failure cases, two rule improvements, and the Sonia narration you're "
            "hearing now. The classifier and training data did not change, and the "
            "development-set improvement did not transfer to the held-out set."
        ),
        "message": None,
        "wait_time": 1.0,
    },
    {
        "caption": "Scams often create urgency or ask people to share private details.",
        "narration": "Scam messages often create urgency or ask people to share private details.",
        "message": None,
        "wait_time": 1.2,
    },
    {
        "caption": "Example: a fictional bank KYC warning asks for an OTP.",
        "narration": "Here is a fictional bank KYC warning asking for a one-time password.",
        "message": "Urgent: MangoLeaf Bank KYC expires today. Share your OTP immediately to avoid account block.",
        "expected_label": "scam",
        "wait_time": 1.4,
    },
    {
        "caption": "Scam wording can mix English and Hindi.",
        "narration": "Scam wording can mix English and Hindi.",
        "message": "Aapka naam lucky draw mein hai! Rs 8,000 jeetne ke liye processing fee bhejo abhi.",
        "expected_label": "scam",
        "wait_time": 1.4,
    },
    {
        "caption": "A genuine-sounding transaction alert can mention a bank without asking you to act.",
        "narration": "A genuine transaction alert can mention a bank without asking you to take action.",
        "message": "Bank alert: Rs 450 debited at Cobalt Cafe. Your available balance is Rs 2,300.",
        "expected_label": "safe",
        "wait_time": 1.4,
    },
    {
        "caption": "The simple explanation uses the model score and detected red flags.",
        "narration": "The simple explanation uses the model score and detected red flags.",
        "message": "Your BlueKite Bank account is blocked. Share your OTP now to restore access.",
        "wait_time": 1.4,
        "show_explanation": True,
        "expected_label": "scam",
    },
    {
        "caption": "The app combines a local text model with readable rules.",
        "narration": "The app combines a local text model with clear, readable rules.",
        "message": None,
        "wait_time": 1.2,
    },
    {
        "caption": "Pasted messages stay in this app session; the demo does not save or log them.",
        "narration": "Pasted messages stay in this app session. The demo does not save or log them.",
        "message": None,
        "wait_time": 1.2,
    },
    {
        "caption": "This is guidance only. A low score does not prove a message is safe.",
        "narration": "This tool gives guidance only. A low score does not prove a message is safe.",
        "message": None,
        "wait_time": 1.2,
    },
    {
        "caption": "Thanks for watching. Verify suspicious claims through official channels.",
        "narration": "Thanks for watching. Verify suspicious claims through official channels.",
        "message": None,
        "wait_time": 1.0,
    },
]

# Closing step shown after SCENES. It has no narration audio. The metrics are
# read from eval/RESULTS.md when the demo runs; the failure case summarises
# held-out case 1 in docs/FAILURE_CASES.md.
EVALUATION_STEP = {
    "caption": "What's new, and how well does it work?",
    "failure_case": (
        "Held-out failure: “Adani Electricity: Bill of Rs. 3,180 for CA No. "
        "EX152908471 is due on 10-12-2026. Pay via Adani Electricity app or official "
        "site https://adani-electricity.example/pay to avoid late fee.” This genuine "
        "message gets a High risk because payment and link rules both match."
    ),
    "limits": (
        "Limits: the combined set has only 70 fictional messages. One author wrote the "
        "scam and genuine files separately, while an AI assistant wrote and tuned on the "
        "development set. These figures are not real-world accuracy."
    ),
    "wait_time": 18.0,
}


def read_evaluation_metrics(path: Path = RESULTS_FILE) -> dict[str, dict[str, str]] | None:
    """Read combined held-out and development AFTER metrics from eval/RESULTS.md."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None

    _, combined_found, combined_rest = text.partition(
        "### Original v1.0.0 rules on the combined set"
    )
    _, development_found, development_rest = text.partition(
        "### Metrics, before and after"
    )
    if not combined_found or not development_found:
        return None

    tables = {
        "combined": combined_rest.split("\n#", 1)[0],
        "development_after": development_rest.split("\n#", 1)[0],
    }
    metrics = {name: {} for name in tables}
    for table_name, table in tables.items():
        for metric_name in ("Precision", "Recall", "F1"):
            # Both tables put the value to display in their last metric column.
            match = re.search(
                rf"^\| {metric_name} \| [^|\n]+ \| ([^|\n]+?) \|",
                table,
                flags=re.MULTILINE,
            )
            if match is None:
                return None
            metrics[table_name][metric_name] = match.group(1).strip()
    return metrics


def evaluation_step_markdown(metrics: dict[str, dict[str, str]] | None) -> str:
    """Build the closing update and results text, with a safe results fallback."""
    if metrics is None:
        numbers = "The evaluation results are in eval/RESULTS.md."
    else:
        combined = metrics["combined"]
        development = metrics["development_after"]
        numbers = (
            "**Combined held-out (author-supplied, frozen rules):** "
            f"precision **{combined['Precision']}**, recall **{combined['Recall']}**, "
            f"F1 **{combined['F1']}** (50 scam, 20 genuine).\n\n"
            "**Development set AFTER (AI-written, used for tuning):** "
            f"precision **{development['Precision']}**, "
            f"recall **{development['Recall']}**, F1 **{development['F1']}**."
        )
    return "\n\n".join(
        [
            whats_new_markdown(),
            numbers,
            EVALUATION_STEP["failure_case"],
            EVALUATION_STEP["limits"],
        ]
    )


def wait(seconds: float, speed: float, on_tick=None) -> None:
    """Pause in one place, update the visible clock, and scale delay by speed."""
    remaining = max(0.0, seconds) * speed
    while remaining > 0:
        tick = min(0.1, remaining)
        time.sleep(tick)
        remaining -= tick
        if on_tick is not None:
            on_tick()

def scene_audio_path(scene_number: int) -> Path:
    """Return the generated audio path for this one-based scene number."""
    return AUDIO_DIR / f"scene_{scene_number:02d}.mp3"


@lru_cache(maxsize=10)
def _audio_data_uri(audio_path: str) -> str:
    """Read and encode each narration once, keeping playback fully local."""
    encoded = base64.b64encode(Path(audio_path).read_bytes()).decode("ascii")
    return f"data:audio/mp3;base64,{encoded}"


def _audio_html(data_uri: str) -> str:
    """Build a player-free audio component that quietly tolerates autoplay blocks."""
    escaped_uri = html.escape(data_uri, quote=True)
    return (
        "<script>"
        f"const audio = new Audio('{escaped_uri}');"
        "audio.autoplay = true;"
        "audio.play().catch(() => {});"
        "window.addEventListener('pagehide', () => { audio.pause(); audio.src = ''; }, {once:true});"
        "</script>"
    )


def play_scene_audio(placeholder, scene_number: int, sound_enabled: bool) -> float:
    """Clear prior narration, then start this scene's audio if it is available."""
    placeholder.empty()
    if not sound_enabled:
        return 0.0

    audio_file = scene_audio_path(scene_number)
    if not audio_file.is_file():
        return 0.0
    try:
        duration = audio_duration_seconds(audio_file)
        markup = _audio_html(_audio_data_uri(str(audio_file.resolve())))
        with placeholder.container():
            components.html(
                markup,
                height=0,
                scrolling=False,
            )
        return duration
    except (OSError, ValueError):
        # Audio is optional; encoding or file errors should never stop the demo.
        placeholder.empty()
        return 0.0

def audio_duration_seconds(audio_path: Path) -> float:
    """Read MP3 frame headers to estimate duration without extra app packages."""
    audio_bytes = audio_path.read_bytes()
    offset = 0
    if audio_bytes.startswith(b"ID3") and len(audio_bytes) >= 10:
        tag = audio_bytes[6:10]
        tag_size = (tag[0] << 21) | (tag[1] << 14) | (tag[2] << 7) | tag[3]
        offset = 10 + tag_size + (10 if audio_bytes[5] & 0x10 else 0)

    mpeg1_layer3 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0]
    mpeg2_layer3 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0]
    sample_rates = [44100, 48000, 32000]
    duration = 0.0
    while offset + 4 <= len(audio_bytes):
        header = int.from_bytes(audio_bytes[offset : offset + 4], "big")
        if header >> 21 != 0x7FF:
            offset += 1
            continue

        version = (header >> 19) & 0b11
        layer = (header >> 17) & 0b11
        bitrate_index = (header >> 12) & 0b1111
        sample_rate_index = (header >> 10) & 0b11
        if version == 0b01 or layer != 0b01 or bitrate_index in (0, 15) or sample_rate_index == 3:
            offset += 1
            continue

        mpeg1 = version == 0b11
        sample_rate = sample_rates[sample_rate_index] // (1 if mpeg1 else 2 if version == 0b10 else 4)
        bitrate = (mpeg1_layer3 if mpeg1 else mpeg2_layer3)[bitrate_index] * 1000
        padding = (header >> 9) & 1
        frame_length = int((144 if mpeg1 else 72) * bitrate / sample_rate) + padding
        if frame_length < 4 or offset + frame_length > len(audio_bytes):
            offset += 1
            continue

        duration += (1152 if mpeg1 else 576) / sample_rate
        offset += frame_length

    if duration > 0:
        return duration
    # Edge TTS uses a 48 kbit/s MP3 stream by default; this is a safe fallback
    # for a valid but unusual frame layout that the small parser cannot read.
    return len(audio_bytes) * 8 / 48000

def scene_target_duration(message: str | None, speed: float, audio_duration: float, pause: float) -> float:
    """Bound scene duration to the longer of typing/audio plus a short pause."""
    typing_duration = len(message or "") * 0.018 * speed
    return max(typing_duration, audio_duration) + min(pause * speed, 0.3)


def _show_typed_message(message: str, placeholder, speed: float, update_clock) -> None:
    """Reveal fictional demo text a character at a time in a text-box style."""
    for end in range(1, len(message) + 1):
        visible_text = html.escape(message[:end])
        placeholder.markdown(
            '<div style="border:1px solid #aab4c0; border-radius:0.5rem; '
            'padding:0.8rem; min-height:4rem; white-space:pre-wrap; '
            'background:rgba(128,128,128,0.06);">'
            f"{visible_text}</div>",
            unsafe_allow_html=True,
        )
        update_clock()
        wait(0.018, speed, update_clock)


def run_demo(speed: float = 1.0, sound_enabled: bool = True) -> None:
    """Play the guided demo using only fictional examples and local analysis."""
    if speed < 0:
        raise ValueError("speed must be zero or greater")

    preparation_caption = st.empty()
    preparation_caption.caption("Preparing the demo...")
    with st.spinner("Preparing the demo..."):
        warm_model()
    preparation_caption.empty()

    started_at = time.monotonic()
    # The closing evaluation step follows the scenes.
    total_steps = len(SCENES) + 1
    caption_placeholder = st.empty()
    progress_bar = st.progress(0.0)
    # Keep narration in its own slot before the content area. It never shares or
    # clears the message and result placeholders used by the scene renderer.
    audio_placeholder = st.empty()
    scene_placeholder = st.empty()
    message_placeholder = st.empty()
    result_placeholder = st.empty()
    def update_caption(step_number: int, caption: str) -> None:
        elapsed = time.monotonic() - started_at
        caption_placeholder.caption(
            f"Guided demo · Step {step_number}/{total_steps}: {caption} · "
            f"Elapsed {elapsed:.1f}s"
        )

    try:
        for index, scene in enumerate(SCENES, start=1):
            scene_started = time.monotonic()
            message = scene["message"]
            audio_duration = 0.0
            try:
                progress_bar.progress(index / total_steps)
                update_caption(index, scene["caption"])
                scene_placeholder.info(scene["caption"])
                message_placeholder.empty()
                result_placeholder.empty()

                # Start optional narration first, but isolate any player failure
                # so it can never skip the text animation or the real analysis.
                try:
                    audio_duration = play_scene_audio(
                        audio_placeholder, index, sound_enabled
                    )
                except Exception:
                    LOGGER.exception("Narration component failed at demo step %s", index)
                    scene_placeholder.warning(
                        "Narration could not play; continuing the demo silently."
                    )

                # Scene work always completes before the timing wait: audio time
                # does not control whether the message is typed or analyzed.
                if message:
                    _show_typed_message(
                        message,
                        message_placeholder,
                        speed,
                        lambda: update_caption(index, scene["caption"]),
                    )
                    analysis = analyze_message(message)
                    render_result(
                        message,
                        result_placeholder,
                        show_explanation=scene.get("show_explanation", False),
                        analysis=analysis,
                    )

                update_caption(index, scene["caption"])
                elapsed = time.monotonic() - scene_started
                # Typing and narration overlap; wait for the longer one plus
                # the short pause, accounting for time spent rendering content.
                target_duration = scene_target_duration(
                    message,
                    speed,
                    audio_duration,
                    scene["wait_time"],
                )
                wait(
                    max(0.0, target_duration - elapsed),
                    1.0,
                    lambda: update_caption(index, scene["caption"]),
                )
            except Exception:
                LOGGER.exception("Guided demo rendering failed at step %s", index)
                message_placeholder.empty()
                result_placeholder.empty()
                scene_placeholder.error(
                    "This demo scene could not be displayed. You can still try a message below."
                )

        # Closing step: evaluation results, one known failure, and the limits.
        try:
            audio_placeholder.empty()
            result_placeholder.empty()
            progress_bar.progress(1.0)
            update_caption(total_steps, EVALUATION_STEP["caption"])
            scene_placeholder.info(EVALUATION_STEP["caption"])
            message_placeholder.markdown(evaluation_step_markdown(read_evaluation_metrics()))
            wait(
                EVALUATION_STEP["wait_time"],
                speed,
                lambda: update_caption(total_steps, EVALUATION_STEP["caption"]),
            )
        except Exception:
            LOGGER.exception("Guided demo evaluation step failed")

    finally:
        # Clearing the player stops audio on completion and on interruption.
        caption_placeholder.empty()
        progress_bar.empty()
        scene_placeholder.empty()
        message_placeholder.empty()
        result_placeholder.empty()
        audio_placeholder.empty()

    st.success("Demo complete. Try your own message below.")
