# claude-code-project

فيديو «آية اليوم للحفظ»: القارئ ياسر الدوسري مرة، ثم صوتي مرتين، على البطاقة الخضراء.

- `.claude/skills/quran-ayah-video/`: المهارة. الخطوات بالترتيب في `SKILL.md`، والسكربتات في `scripts/`.
- `quran-audio/*.json`: إعدادات فيديو الأنفال 2 (`anfal-002-x3.json` هو الترتيب المعتمد).

ملفات الصوت والفيديو لا تُرفع إلى المستودع، والمهارة تنزّلها أو تولّدها. إعدادات JSON تحتاج هذه الملفات في `quran-audio/`.

التشغيل:

```bash
python3 .claude/skills/quran-ayah-video/scripts/make_video.py quran-audio/anfal-002-x3.json
```
