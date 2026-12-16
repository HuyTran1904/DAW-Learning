# Verification

## Milestone 1: core meter cross-check (2026-12-14)

The local baseline at commit `556c578` passed 69 tests on Windows x64 with Python 3.11.9. Its [Windows acceptance workflow](https://github.com/HuyTran1904/DAW-Learning/actions/runs/48553658534) also passed. The revised Analyzer passed 70 tests on the same host. Edge 159.0.4402.55 verified WAV playback, the FL Studio guidance, and the A/B output sequence 440 Hz → 880 Hz → 440 Hz → silence. Playback was measured in the browser with its audio output muted.

Run `python tests/compare_ffmpeg.py /path/to/ffmpeg` from the installed workspace. The script feeds identical 48 kHz, one-second PCM16 WAV bytes to the app and to FFmpeg. FFmpeg runs [astats and ebur128](https://ffmpeg.org/ffmpeg-filters.html) with no gain, channel conversion or sample-rate override. The optional `imageio-ffmpeg==0.6.0` wheel supplied FFmpeg 7.1 Essentials for this Windows run. FFmpeg is not a runtime or CI dependency.

| Synthetic WAV | App peak / RMS (dBFS) | FFmpeg peak / RMS (dBFS) | App / FFmpeg integrated (LUFS) |
| --- | --- | --- | --- |
| A: 1 kHz mono, peak 0.5 FS | −6.020600 / −9.030881 | −6.020335 / −9.030616 | −9.066 / −9.0 |
| B: same samples with −6 dB gain, rounded to PCM16 | −12.021078 / −15.031148 | −12.020813 / −15.030883 | −15.066 / −15.0 |
| A duplicated to stereo, right polarity inverted | −6.020600 / −9.030881 | −6.020335 / −9.030616 | −6.055 / −6.0 |
| All zeros | −∞ / −∞ | −∞ / −∞ | unavailable / −70.0 (summary floor) |

Peak is the maximum absolute decoded sample. RMS pools squared samples over both frames and channels. Convert both by `20 log10(amplitude / FS)`. A sine at 0.5 FS has an ideal peak near −6.021 dBFS and RMS near −9.031 dBFS. App B−A is −6.00048 dB peak and −6.00027 dB RMS. Stereo inversion leaves pooled RMS unchanged, while summing weighted channel energy adds about 3.01 LU to the mono reading. The 0.001 dB comparison tolerance allows for the PCM16 full-scale convention (32767 versus 32768 changes the result by about 0.00027 dB) and reporting precision. The 0.2 LU tolerance applies to these steady fixtures and allows for FFmpeg's 0.1 LU summary steps and K-weighting implementation differences. Observed maxima were 0.000265 dB and 0.066 LU. This comparison does not establish conformance for gated programme material or true peak.

The analytic suite also checks a three-sample PCM16 vector with hits at both rails, a non-silent clip shorter than the 400 ms LUFS block, all-zero input, DC, malformed and truncated WAV, and opposite-polarity stereo. The 440/1000 Hz test allows one Welch bin (48,000 / 4,096 ≈ 11.72 Hz) because the FFT samples a discrete frequency grid. Rail counts indicate a listening check, not proof of audible distortion.

Pitch and BPM remain estimates. Two generated stress probes document current failure modes without using external recordings. A 220 Hz tone at amplitude 0.01 plus a dominant 440 Hz harmonic at amplitude 0.23 yielded about 440.01 Hz. An evenly spaced synthetic click every 0.25 s, intended as eighth notes of 120 BPM, yielded 240 BPM. The intended pulse is ambiguous without an accent pattern or a user-set grid. This slice does not validate either estimator on labelled real performances.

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
