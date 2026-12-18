# Curriculum plan

The expanded catalog adds pulse, piano triads, voice leading, drum and bass groove, vocal comping, arrangement and final demo quality control. Each lesson has a concrete output and a listening criterion. Learners can save one rubric review per skill and version in the local database. Execution and explanation have independent ratings and require written evidence. Reviewing multiple takes supports a human judgment about transfer and consistency. These ratings do not automatically change prerequisite checklist state or certify mastery.
The starter catalog in `coach/curriculum.py` uses stable English IDs and Vietnamese lesson text. Signal flow leads to both gain staging and spectrum reading. Gain staging leads to level balance. EQ brings together level balance and spectrum reading. The viewer allows exploration in either direction. Prerequisites describe recommended preparation; viewing a lesson does not record completion.

For gain staging, identify the input meter, record 30 seconds dry, locate full-scale hits, lower input gain and record a second take. Compare measurements and listen at matched playback level. Save the explanation and repeat on a fresh take before human mastery review.

The expanded graph contains 65 skills with stable identifiers. The lesson_progress table stores one current journal entry per skill. Study, practice and review count toward checklist completion. Syllabus entries associate source lessons and dates with skills. The mastery table references two distinct performance reviews and a human-written rationale. Editing or deleting referenced evidence revokes confirmation through foreign keys.

Bảng coach/lesson_guides.tsv cung cấp giải thích, ví dụ trong DAW và lỗi thường gặp cho từng ID trong lesson_checks.tsv. Khi thêm bài, cập nhật cả hai bảng và danh sách kỹ năng. Kiểm tra thứ tự tiên quyết, nghe WAV và thử thao tác với dự án riêng.

## Production practice

The paired scores in `coach/lesson_audio.py` drive both WAV and MIDI. Use 120 BPM, play A from zero and start B at 2.25 seconds. Each excerpt lasts four beats. MIDI preserves pitches, note lengths and rests. Playback timbre depends on the instrument.

| Lesson ID | Repeatable check | Limit |
| --- | --- | --- |
| bass_808 | Compare beat three against C, then measure the stable tail in a recorded take. | The sine example omits pitch slides and kick interaction. |
| sample_chop | Reorder the four half-second slices of A as 1, 3, 2, 4 and compare with B. | The synthetic slices already fade at the edges. Check real cuts for clicks. |
| hook_writing | Sing the same four syllables over both endings. | Instrumental playback cannot test diction. |
| countermelody | Mute the last two notes in B and listen against A. | Long releases may overlap in the learner's patch. |
| transitions | Tap through the missing third beat and check that beat four still starts at 1.5 seconds. | Check the actual effects return for a lingering tail. |

## Vocal practice

In **Cây kỹ năng**, open **Nghe mẫu và kiểm tra kiến thức**. Download the WAV to compare A and B on the same timeline, with B starting at 2.25 seconds. These local signals use four synthetic syllables at 120 BPM. Listen to the same passage in a fresh recording before documenting a choice in the practice journal.

| Lesson ID | Repeatable check | Limit |
| --- | --- | --- |
| mic_placement | Compare the 80 Hz burst before each vowel. In B its amplitude is one quarter of A. | Record multiple takes to distinguish placement from breath changes. |
| vocal_eq | Inspect 100–200 ms of the first vowel in each segment. Only the 660 Hz partial drops by about 6 dB. | A bell filter affects adjacent frequencies on real vocals. |
| de_essing | Compare the first 80 ms of each beat and then the unchanged vowel. | The noise burst models sibilance. Check intelligibility on sung words. |
| delay_throw | Align the final repeat with the fourth syllable by shifting it back 250 ms. | Check the return against the next phrase in the actual mix. |
| vocal_arrangement | Subtract A from B to isolate C4 on beats three and four. | Compare actual doubled takes for timing and diction. |

## Mixing practice

Use **Cây kỹ năng → Nghe mẫu và kiểm tra kiến thức**. For stereo width and polarity, enable **Gộp mono để nghe thử** to hear (L + R) / 2 at the original gain. The WAV download always keeps both channels. The silent B in the polarity example demonstrates complete cancellation.

| Lesson ID | Repeatable check | Limit |
| --- | --- | --- |
| transient_shape | Compare the first 30 ms of each drum hit and check that the tails match. | Other drums may have shorter attacks. |
| sidechain | Listen for the bass recovering over 300 ms after each click. | The example uses a fixed gain curve. Check the actual compressor meter. |
| stereo_width | Compare A and B in mono. Only the shared 220 Hz tone remains. | Real stereo recordings may have time offsets and partial cancellation. |
| mix_automation | Compare the 440 Hz part in the two middle beats against the outer beats. It falls by 3 dB while 110 Hz stays constant. | Check lyrics in the full mix before choosing a gain change. |
| reference_mix | Compare the relative levels at 110 and 880 Hz, then repeat in reverse order. | Equal RMS does not guarantee equal perceived loudness. |
| saturation | Check for new peaks at 660 and 1100 Hz above a 220 Hz fundamental at matched RMS. | The example uses symmetric tanh processing. Other processors can produce different harmonics. |

## Mastering practice

Open **Nghe mẫu và kiểm tra kiến thức** in any of the six Mastering lessons. The table measures the same PCM frames as the individual WAV downloads. A spans 0–2 seconds and B spans 2.25–4.25 seconds. The gap is excluded. The original combined WAV remains available. Reopen each clip in Analyzer and repeat the measurement on the complete deliverable. A dash denotes an unavailable measure.

| Lesson ID | Check on the local fixture | Limit |
| --- | --- | --- |
| mastering | Compare strong and weak hits against the integrated loudness of each excerpt. | Check multiple passages before deciding on dynamics. |
| crest_factor | At equal sample peak, A has about 7.2 dB more crest than B. | Short-term crest does not measure the entire arrangement. |
| intersample_peak | Subtract the sample peak from the interpolated peak. B has about a 3 dB gap and A has less than 0.02 dB. | The 4× interpolation is an estimate. Use a calibrated true-peak meter for delivery. No listening is required for these high tones. |
| limiter_chain | Moving the 6 dB gain after the hard ceiling raises the sample peak by 6 dB. | Real limiter envelopes vary. Check the final output of the chain. |
| translation | Compare 110 Hz and 440 Hz. Only the lower tone drops by 12 dB. | Repeat with the same file across actual playback systems. |
| export_qc | Listen to the last half-second of each two-second WAV. B ends in silence despite matching file duration. | Inspect the tail and format of the actual deliverable. |

## Workbook and release practice

In **Cây kỹ năng**, expand **Tài liệu thực hành và tiêu chí hoàn thành**. The Markdown download lists each prerequisite once, followed by the selected skill. The duration is the sum for the whole path including completed steps. Save the worksheet separately from Studio. It contains no learner records. The references give context for a practical task, not proof of learning. External pages open only on request.

Add one row per skill to `lesson_resources.tsv`. Use the existing catalog ID, append a slash and section for multi-section IDs, or use `kit` for the local delivery packet. Keep the graph prerequisite-first. Run `python -m coach.check_install` before distribution. In the seven business lessons, download the practice ZIP, read the fictional ledger, sum both stems at unity and compare the result with mix-B. Full-file SHA-256 includes metadata. Mismatches require inspection even if the audio sounds identical.

## Keyboard practice

The seven piano lessons below use the same four-beat scores for WAV, MIDI and local performance comparison. Pitch IDs use MIDI 60 for middle C. A matching note list never changes mastery, quiz results or the journal.

| Skill | Practice evidence | Repeatable check and limitation |
| --- | --- | --- |
| finger_crossing | Two passes through C–D–E–F | Inspect the timing at F and observe the thumb separately. MIDI cannot identify the finger. |
| broken_chords | Block C major and C–E–G–E | Check note onsets per beat with pedal off. The comparison ignores sustain. |
| lead_sheet_comp | C on beat one, G on beat three | Count the rests and check note lengths in Piano roll. The rest test detects new attacks only. |
| keyboard_timing | Low C on one and three, E and G on two and four | Move one note and compare signed millisecond offsets. The chosen MIDI channel cannot establish which hand played a note. |
| piano_velocity | Four equal attacks and alternating velocity values | Compare 80 with 100/60 on the same patch. MIDI velocity does not measure physical force. |
| piano_gate | Four onsets spaced 500 ms apart with holds of 125 or 450 ms | Compare the silent intervals on a short-release instrument. Note Off may precede the audible end. |
| piano_pedal | Equal 250 ms key holds with 125 ms additional sustain in B | Inspect CC64 on the note track and channel. Test with the original instrument since the monitor implements binary sustain. |

### Thực hành chuyển hợp âm

Hai bài `voice_leading` và `sevenths` dùng chung phòng ii–V–I trong 12 giọng trưởng. Bài dẫn bè giữ lớp cao độ và bass, so tổng khoảng dịch của ba bè trên. Bài bậc chín giữ nguyên bốn bè rồi thêm một bè cao. Dùng MIDI ba ô để kiểm tra riêng cao độ, quãng tám và số lần nhân đôi. Lưu ý trường hợp hợp âm có cùng lớp cao độ nhưng khác cách xếp.

Các chủ đề tai 30, 31, 32 lần lượt luyện màu bậc chín, hướng bè dẫn và sự khác nhau giữa add9, maj9 và hợp âm át thêm chín. Mã cũ được giữ để có thể phát lại lịch sử. Lịch ôn trắc nghiệm và nhận xét MIDI là hai loại bằng chứng riêng.

### Thực hành ghép câu

Bàn ghép dùng chung cho `vocal_comp` và `vocal_edit`. Người học giữ nguyên hai nguồn, thử một điểm nối và lưu quyết định dưới dạng mốc. Đối chiếu từng mốc ở hai điều kiện solo và có nhạc nền. Nêu vị trí, mô tả thay đổi nghe được, ghi giới hạn của số đo rồi thử lại một cách ghép khác. Một lần nạp lại đúng WAV xác nhận tính nhất quán của dữ liệu, chưa xác nhận kỹ năng nghe.

Ba chủ đề luyện tai có mã 33–35 nối tới `vocal_comp`, `de_essing` và `vocal_edit`. Mẫu tổng hợp dùng hai pha lệch nhau, nhiễu dải cao và hai bè tách bằng cao độ. Thử lại trên giọng thật vì nhả chữ, nhiễu phòng và tương tác giữa hai lần thu có thể làm kết quả nghe thay đổi.

### Thực hành thiết kế âm thanh

Bài `sound_design` mở bàn synth với hai âm sắc A/B trên cùng câu MIDI. So Attack khi giữ 220 và 1000 ms, sau đó thử lọc thông thấp và thêm một lớp cho các nốt vào từ nửa câu. Ghi mốc nghe và tỷ lệ năng lượng từ 2 kHz cho từng lớp. Chỉ so từng thay đổi khi các tham số còn lại được giữ nguyên. Lặp trong bản phối để xác nhận độ rõ của giai điệu, vì số đo dải cao không đánh giá được lựa chọn nghệ thuật.

Ba chủ đề tai 36–38 luyện dạng sóng, Attack của synth và lọc thông thấp. Mẫu tai có giới hạn số hài riêng để câu hỏi tái tạo được ở 16 kHz. Bàn synth phát ở 44,1 kHz và giới hạn số hài theo cao độ. Lượt trả lời được lưu qua cơ chế ôn hiện có. Việc xuất âm sắc không xác nhận thành thạo.
