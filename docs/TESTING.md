# Verification

Workspace tests cover discovery of existing snapshots, independent deletion of profiles and versions, and both UTC boundaries of a Vietnam-local week. A Streamlit flow saves a reflection, opens the dashboard, follows its weekly-review action and reopens the saved practice log in a fresh session.

History tests use a temporary database. Saving two synthetic takes at a 2:1 amplitude ratio must give approximately +6.02 dB RMS and +6.02 LU. A fresh UI session must reopen the comparison, require confirmation to delete B and preserve A.
Run python -m pytest. Generate audio in memory, serialize WAV and pass through the same decoder as the UI. Check a known sine peak/RMS, dominant frequency, gated loudness, channel independence, rail counts, invalid input and silence. Streamlit AppTest exercises rendering. Server health confirms startup; listening quality requires human review.

The MP3 test encodes a known 440 Hz tone, decodes it through the production analyzer and checks its spectrum, duration, feedback and player rendering. A separate test covers the WAV-only uploader on systems without the codec.

## Browser audio acceptance

Start Streamlit locally and run `node tests/browser_audio_smoke.cjs` from the repository in a second terminal with Node 22 or later. The script waits for the server health endpoint, then opens a temporary browser profile. Set `COACH_PORT` if the app uses another port. Set `COACH_BROWSER` to a Chrome, Chromium or Edge executable when it is outside the default location. The previous `COACH_EDGE` setting is also supported.

The test uploads a synthetic WAV and waits for the HTML audio playhead to advance. It then loads separate 440 Hz and 880 Hz files into the reference comparison, starts the loop and switches A → B → A. A passive Web Audio analyser measures the dominant frequency after the player's gain stages and checks silence after stopping. Playback runs muted. This validates the browser signal path. Physical speakers, headphones and perceived listening quality require a separate listening session.

Verified on Linux with Chromium 158.0.8127.0 and Node 24.22.3.

## Windows acceptance workflow

Pull requests and manual dispatches run the Python suite on Windows with Python 3.11, followed by the browser audio smoke test with Node 22 and Edge. The workflow starts Streamlit, waits for its health endpoint and shuts it down after the browser exits. The GitHub run result is the Windows acceptance record for each revision.

## Optional tutor acceptance

Run `python tests/live_ollama.py MODEL` with a running local Ollama service and installed weights. On Linux, Ollama 0.6.8 and qwen2.5:0.5b passed both inference requests. The generated 440 Hz fixture measured −17.72 LUFS and the router selected the loudness topic.
