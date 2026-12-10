# Verification

Workspace tests cover discovery of existing snapshots, independent deletion of profiles and versions, and both UTC boundaries of a Vietnam-local week. A Streamlit flow saves a reflection, opens the dashboard, follows its weekly-review action and reopens the saved practice log in a fresh session.

History tests use a temporary database. Saving two synthetic takes at a 2:1 amplitude ratio must give approximately +6.02 dB RMS and +6.02 LU. A fresh UI session must reopen the comparison, require confirmation to delete B and preserve A.
Run python -m pytest. Generate audio in memory, serialize WAV and pass through the same decoder as the UI. Check a known sine peak/RMS, dominant frequency, gated loudness, channel independence, rail counts, invalid input and silence. Streamlit AppTest exercises rendering. Server health confirms startup; listening quality requires human review.

The MP3 test encodes a known 440 Hz tone, decodes it through the production analyzer and checks its spectrum, duration, feedback and player rendering. A separate test covers the WAV-only uploader on systems without the codec.
