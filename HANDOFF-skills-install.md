# סיכום: התקנת כלים מהקרוסלה של artem.novitckii

מקור: https://www.instagram.com/p/DgWi40wlHbD/ (קרוסלה "10 GitHub repos", 12 שקופיות).
הרשימה נמצאת רק בתמונות, והכיתוב לא כולל שמות. השקופיות נקראו אחת אחת.

## 10 הכלים בקרוסלה

| # | כלי | מה עושה | כוכבים בשקופית |
|---|---|---|---|
| 1 | yt-dlp | מוריד וידאו מכל רשת חברתית | 211K |
| 2 | Handy | הכתבה קולית מקומית (אפליקציית Mac) | 41K |
| 3 | Diagram Design | תרשימים מעוצבים | 75K |
| 4 | Humanizer | `/humanizer` מנקה ניסוחי AI | 75K |
| 5 | Hyperframes | עריכת וידאו עם מוושן גרפיקס | 92K |
| 6 | OpenMontage | סטודיו וידאו עם 12 סוכנים | 84K |
| 7 | Chatterbox | שיבוט קול מקומי | 28K |
| 8 | Ollama | מודלים מקומיים | 188K |
| 9 | Superpowers | workflow של מהנדס בכיר לסוכן קוד | 329K |
| 10 | Paperclip | חברה של סוכני AI | 118K |

## החלטות שלך

- 1 yt-dlp: להשאיר ולבדוק שעובד לכל הרשתות, בלי קרדיטים של VidIQ.
- 2 Handy: לא חייב. לא הותקן (אפליקציית Mac).
- 3 Diagram Design: להתקין.
- 4 Humanizer: להתקין.
- 5 Hyperframes: לבדוק למה לא מעודכן ולתקן.
- 6 OpenMontage: לא להתקין. חופף ל-Hyperframes ול-`media-use`.
- 7 Chatterbox: להתקין.
- 8 Ollama: לא צריך (אין כרטיס מסך).
- 9 Superpowers: לא.
- 10 Paperclip: לא צריך.

## אימות שנעשה

כוכבים ב-GitHub התאימו לשקופיות:
- blader/humanizer: 75,253 כוכבים.
- cathrynlavery/diagram-design: 75,904 כוכבים.
- OpenMontageInc/OpenMontage: 84,441 כוכבים, תיאור זהה לשקופית.

קוד הסקילים לא נקרא לעומק.

## מה בוצע (רק בסביבת הענן Default)

- yt-dlp: היה מותקן. הרשת בסביבה נפתחה לגמרי (`unrestricted`), כי שרתי הוידאו של אינסטגרם מתחלפים.
  - עובד: הורדת ריל מאינסטגרם (קובץ 5MB). TikTok ופייסבוק: חילוץ מידע עובד, הורדה לא נבדקה.
  - לא עובד בענן: YouTube (403 / "Sign in to confirm you're not a bot", צריך `--cookies-from-browser` על המחשב), Vimeo (דורש התחברות).
  - לא נבדק באמת: X (שני הטוויטים שנבדקו לא הכילו וידאו).
- סקיל `video-download` נכתב בריפו הזה: `.claude/skills/video-download/SKILL.md`. מנחה את Claude להשתמש ב-yt-dlp ולא ב-VidIQ. נדחף לענף `ccr-97c3a405-3l1363`.
- Humanizer: `blader/humanizer`, commit `a32f24407364c74c812b43c15926d638bee1e072`. מותקן כסקיל בענן.
- Diagram Design: `cathrynlavery/diagram-design`, commit `795eec47fd376e5dda0b9e056a49520060cd2f13`. מותקן כסקיל בענן.
- Hyperframes: הסקילים היו מותקנים אבל ה-CLI לא. הותקן `npm i -g hyperframes` (0.10.2, הגרסה האחרונה).
- Chatterbox (0.1.7): מותקן ב-`~/.local/share/chatterbox/venv`. נבדקה יצירת קול (3 שניות אודיו ב-21 שניות על CPU). נדרש `setuptools<81`, אחרת קורס.
- סקריפט ההקמה של סביבת הענן Default עודכן כך שיתקין את כל אלה בסשנים חדשים. הוא לא נבדק בסשן טרי.

## מה לא בוצע

- כלום לא הותקן על המחשב שלך (DESKTOP-90RP4FO). הסשן בענן לא מצליח להתחבר אליו: התיקיות studio, ICTera ו-engine מסומנות `not_available`, גם אחרי עדכון האפליקציה.
- נשלחה בקשה להתקנה מקומית לצ'אט "הסטודיו · סגנון עריכה". לא ידוע אם בוצעה.
- 9 צ'אטים קיבלו הודעה עם הפרטים. צ'אט "גליתוש · עריכה" לא קיבל (מזהה שגוי). שאר הצ'אטים לא נשלחו.

## משימה ל-Claude Code על המחשב

התקן ב-`~/.claude/skills` (בלי למחוק דבר קיים; אם תיקייה כזו כבר קיימת, עצור ודווח):
1. humanizer: `git clone --depth 1 https://github.com/blader/humanizer`, העתק `SKILL.md` ו-`LICENSE` ל-`~/.claude/skills/humanizer/`.
2. diagram-design: `git clone --depth 1 https://github.com/cathrynlavery/diagram-design`, העתק את `skills/diagram-design` ל-`~/.claude/skills/diagram-design`.
3. video-download: מהענף `ccr-97c3a405-3l1363` בריפו `yair7883-cyber/ictera-cards`, העתק `.claude/skills/video-download` ל-`~/.claude/skills/video-download`.
4. אופציונלי: `npm i -g hyperframes`. Chatterbox דורש Python 3.11 ו-`pip install chatterbox-tts "setuptools<81"`, והוא רץ יפה רק עם כרטיס מסך.

## דברים שכדאי לדעת

- הרשת של סביבת Default פתוחה עכשיו בכל הסשנים. אפשר להחזיר הגבלה בהגדרות הסביבה.
- אישרת בכרטיס שהסשן בענן יגיע למחשבים שלך. זה מגביל אותו למכשירים המהימנים, ולא ניתן לבטל.
