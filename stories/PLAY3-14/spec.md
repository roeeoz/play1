# מפרט פיצ'ר: דגל ‎--version‎ מדפיס את גרסת ה-CLI

## 1. Feature Overview

- **מה בונים:** פקודה חדשה ‎`play1`‎ שהיכולת היחידה שלה היא הדגל ‎`--version`‎: הוא מדפיס שורה אחת ‎`play1 <version>`‎ ויוצא בקוד 0. בלי ארגומנטים הפקודה מדפיסה שורת שימוש אחת ויוצאת בקוד 0. הגרסה נקראת ממקור אחד: הגרסה ב-`pyproject.toml`.
- **הבעיה:** מפתח לא יכול לדעת היום מאיזו גרסה (build) של play1 הוא מריץ.
- **משתמשים:** מפתחים פנימיים שמריצים את כלי play1, לעתים בתוך החלפת פקודה ‎`$(...)`‎ (זיכרון מוצר: users-internal-devs-shell-substitution).

**מה נמצא בקוד היום (ענף `main`, ‏c7252c1):**

- אין פקודה בשם ‎`play1`‎. ב-`pyproject.toml` (‏`[project.scripts]`) מוגדרות ארבע פקודות: ‎`pdf-extract`‎, ‎`testbed-num-summary`‎, ‎`testbed-hello`‎ ו-‎`guestbook`‎. שם החבילה הוא ‎`testbed-utils`‎.
- הגרסה ‎`0.1.0`‎ כתובה כבר בשני מקומות: ‏`pyproject.toml:7` (‏`version = "0.1.0"`) ו-‏`src/testbed_utils/__init__.py:28` (‏`__version__ = "0.1.0"`).
- אף פקודה לא מקבלת היום ‎`--version`‎.

## 2. Goals & Non-Goals

### Goals

- פקודה חדשה ‎`play1`‎ מותקנת עם החבילה, לצד ארבע הפקודות הקיימות.
- מפתח מריץ ‎`play1 --version`‎ ומקבל שורה אחת ‎`play1 <version>`‎ וקוד יציאה 0.
- הגרסה נכתבת במקום אחד בלבד: ‏`pyproject.toml`. ‏`testbed_utils.__version__` נשאר, עם אותו ערך, אבל נגזר מהמקור הזה ולא נכתב שוב.
- בדיקה אוטומטית ב-`tests/` מכסה את הדגל.

### Non-Goals

- הוספת ‎`--version`‎ לפקודות הקיימות (‎`pdf-extract`‎, ‎`testbed-num-summary`‎, ‎`testbed-hello`‎, ‎`guestbook`‎) או כל שינוי בהתנהגותן.
- יכולות נוספות לפקודה ‎`play1`‎ מעבר ל-‎`--version`‎ ולשורת השימוש.
- שינוי של מספר הגרסה עצמו (‎`0.1.0`‎) או של תהליך שחרור הגרסאות.
- הסרה של ‎`testbed_utils.__version__`‎ או שינוי הערך שהוא מחזיר.
- דגל קצר ‎`-V`‎.

## 3. Functional Requirements

- **FR1** — החבילה מתקינה פקודה חדשה בשם ‎`play1`‎, בנוסף לארבע הפקודות הקיימות.
- **FR2** — ‎`play1 --version`‎ מדפיס ל-stdout שורה אחת בדיוק: ‎`play1 <version>`‎ (היום ‎`play1 0.1.0`‎), בלי טקסט נוסף ובלי פלט ל-stderr, ויוצא בקוד 0.
- **FR3** — ‎`play1`‎ בלי ארגומנטים מדפיס ל-stdout שורת שימוש אחת, ‎`usage: play1 [--version]`‎, ויוצא בקוד 0.
- **FR4** — ‎`play1`‎ עם כל ארגומנט אחר (למשל ‎`--foo`‎) מדפיס שגיאה בשורה אחת ל-stderr, לא מדפיס כלום ל-stdout, ויוצא בקוד 2. *(הנחה — ראו §9.)*
- **FR5** — הגרסה כתובה במקום אחד בלבד, ‏`pyproject.toml`. ‏`<version>` בפלט של FR2 ו-`testbed_utils.__version__` שניהם נגזרים ממנו ומחזירים את אותו ערך; המחרוזת ‎`0.1.0`‎ לא כתובה שוב בקוד.
- **FR6** — ‏`testbed_utils.__version__` ממשיך להתקיים ומחזיר את אותו ערך כמו היום (‎`0.1.0`‎).
- **FR7** — בדיקה ב-`tests/`, שרצה ב-`pytest`, מריצה את ‎`--version`‎ ומוודאת את השורה המדויקת ואת קוד היציאה 0.
- **FR8** — ארבע הפקודות הקיימות לא משתנות.

## 4. User Experience & Behavior

- **הזרימה:** המפתח מריץ ‎`play1 --version`‎ ורואה ב-stdout ‏‎`play1 0.1.0`‎ ושורה חדשה, בלי כלום ב-stderr. קוד היציאה 0.
- **פורמט:** המילה ‎`play1`‎, רווח אחד, מחרוזת הגרסה. בלי קידומת ‎`v`‎ ובלי טקסט נוסף, כך ש-‎`$(play1 --version)`‎ מחזיר בדיוק את השורה הזאת.
- **בלי ארגומנטים:** ‎`play1`‎ מדפיס ‎`usage: play1 [--version]`‎ ויוצא בקוד 0.
- **ארגומנט לא מוכר:** שגיאה בשורה אחת ב-stderr, stdout ריק, קוד יציאה 2.
- אין ממשק גרפי, ולכן כלל המותג (כפתור ראשי בטורקיז) לא חל כאן.

## 5. Acceptance Criteria

1. `--version` prints one line, `play1 <version>`, and exits 0.
2. The version is read from one place in the code, not hard-coded twice.
3. A test covers the flag.
4. `play1` run with no arguments prints one usage line, `usage: play1 [--version]`, and exits 0.
5. The version is written only in `pyproject.toml`; `testbed_utils.__version__` still exists, returns the same value as `play1 --version` prints (today `0.1.0`), and is derived from `pyproject.toml` rather than written a second time.

## 6. Dependencies & Constraints (product-level)

- **שערי ה-repository:** ‏`pytest` ב-CI (‏`.github/workflows/ci.yml`, הגדרה ב-`.factory/testing.md`), ושער ה-layout (‏`.factory/plugins/claims-dev/skills/repo-gate/SKILL.md`): קוד Python תחת `src/`, בדיקות תחת `tests/`. הסיפור לא מתנגש באף אחד מהם.
- **הכלל הקבוע לסקריפטים (qa-script-standing-rule)** חל על סקריפטים תחת `qa/`. ‏‎`play1`‎ היא פקודה של החבילה ולא סקריפט `qa/`, ולכן הכלל לא חל עליה; ההתנהגות בארגומנט לא מוכר (FR4) בכל זאת תואמת אותו.
- **מי שנשען על הקיים:** ארבע הפקודות הקיימות (לא משתנות), ו-`testbed_utils.__version__` שהוא חלק מהממשק הציבורי של החבילה (נשאר, עם אותו ערך).

## 7. Technical Design (deferred to STRUCTURE)

מנגנון הקריאה של הגרסה מ-`pyproject.toml`, מיקום המודול של ‎`play1`‎, פירוק הארגומנטים ומבנה הבדיקה נקבעים בשלב STRUCTURE. המגבלות מצד המוצר: מקור אחד לגרסה, הפלט בדיוק כפי שמוגדר ב-FR2–FR4, ו-`__version__` נשאר עם אותו ערך. שאלה לשלב STRUCTURE: איך הגרסה זמינה גם כשהחבילה רצה מתוך ה-checkout בלי התקנה (למשל בבדיקות).

## 8. Open Questions

אין שאלות מוצר פתוחות. שתי השאלות החוסמות הוכרעו על ידי המפתח:

1. **מהי "שורת הפקודה של play1"?** — הוכרע: (a), פקודה חדשה ‎`play1`‎ שהיכולת היחידה שלה היא ‎`--version`‎; בלי ארגומנטים היא מדפיסה שורת שימוש אחת ויוצאת בקוד 0.
2. **מאיזה מקור נקראת הגרסה?** — הוכרע: הגרסה ב-`pyproject.toml` היא המקור היחיד, ו-`testbed_utils.__version__` נגזר ממנה.

## 9. Assumptions

- *ארגומנט לא מוכר:* שגיאה בשורה אחת ל-stderr, stdout ריק, קוד יציאה 2 — השמרני מבין האפשרויות, ותואם את הכלל הקבוע לסקריפטים בפרויקט.
- *נוסח שורת השימוש:* ‎`usage: play1 [--version]`‎.
- *‎`--help`‎:* לא נדרש בסיפור; אם ייתמך, הוא מדפיס את אותה שורת שימוש ויוצא בקוד 0.
- *השם בפלט:* תמיד ‎`play1`‎ באותיות קטנות, כפי שכתוב בקריטריון 1, גם אם הדגל מופעל מפקודה בשם אחר.
- *הגרסה בפלט:* מחרוזת הגרסה כפי שהיא (היום ‎`0.1.0`‎), בלי קידומת ‎`v`‎.
- *‎`-V`‎ קצר:* לא נוסף; רק ‎`--version`‎, כפי שהסיפור מבקש.
- *מיקום הבדיקה:* ב-`tests/` ובהרצה של `pytest`, לפי שער ה-repository.
