# Curriculum plan

The expanded catalog adds pulse, piano triads, voice leading, drum and bass groove, vocal comping, arrangement and final demo quality control. Each lesson has a concrete output and a listening criterion. Learners can save one rubric review per skill and version in the local database. Execution and explanation have independent ratings and require written evidence. Reviewing multiple takes supports a human judgment about transfer and consistency. These ratings do not automatically change prerequisite checklist state or certify mastery.
The starter catalog in `coach/curriculum.py` uses stable English IDs and Vietnamese lesson text. Signal flow leads to both gain staging and spectrum reading. Gain staging leads to level balance. EQ brings together level balance and spectrum reading. The viewer allows exploration in either direction. Prerequisites describe recommended preparation; viewing a lesson does not record completion.

For gain staging, identify the input meter, record 30 seconds dry, locate full-scale hits, lower input gain and record a second take. Compare measurements and listen at matched playback level. Save the explanation and repeat on a fresh take before human mastery review.

The lesson_progress table stores one current journal entry per skill in practice.sqlite3. Learners map their own course references to a skill, record evidence and mark study, practice and self-review independently. All three checks count toward checklist completion. Mastery assessment remains a separate future activity.
