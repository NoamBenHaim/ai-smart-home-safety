from datetime import datetime

# "התיבה השחורה" המרכזית של כל הבית
black_box_log = []

def log_event(room, surface, event_type, cause, action_taken):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    record = {
        "זמן": timestamp,
        "חדר": room,
        "אזור 360°": surface,
        "סוג אירוע": event_type,
        "מקור התקלה": cause,
        "פעולה שבוצעה": action_taken
    }
    black_box_log.append(record)
    return record

def scan_360_room(room_name, room_data, is_missile_alert, app_command="AUTO"):
    surfaces_data = room_data["surfaces"]
    gas_level = room_data["gas_level"]
    people_in_room = room_data["people"]

    # 1. שליטה מהאפליקציה בטלפון או מהטאצ'פאד הייעודי על כל הבית או חדר ספציפי
    if app_command == "HEAT_ON":
        return f"[{room_name}] טאצ'פאד/אפליקציה (360°): מפעיל חימום אחיד מהרצפה ומארבעת הקירות."
    elif app_command == "COOL_ON":
        return f"[{room_name}] טאצ'פאד/אפליקציה (360°): מזרים אוויר קר היקפי מכל הקירות והתקרה."
    elif app_command == "VENTILATE":
        return f"[{room_name}] טאצ'פאד/אפליקציה (360°): מפעיל סירקולציה וטיהור אוויר היקפי."

    # 2. מצב חירום: דליפת גז, רעלים או התרעת טילים
    if gas_level > 30 or is_missile_alert:
        action = f"אוטם את כל פתחי ה-360° ב-{room_name}, מפעיל סינון אוויר ועל-לחץ + מדווח להצלה על {people_in_room} אנשים בחדר"
        log_event(room_name, "מעטפת 360° מלאה", "חירום אוויר / טילים", "זיהוי גז רעיל או התרעה", action)
        return f"[{room_name}] מצב חירום! {action}"

    # 3. סריקת 360° של כל משטח בחדר + נתוני לוח החשמל המרכזי
    alerts = []
    for surface, data in surfaces_data.items():
        temp = data["temp"]
        wire_temp = data["wire_temp"]
        short = data["short"]
        overload = data.get("overload", False)
        blocked = data["blocked"]

        # א. שריפת חשמל -> ניתוק חשמל + גז כיבוי נקי (ללא מים)
        if short:
            action = f"מנתק זרם רק ל-{surface} ב-{room_name}, משחרר גז כיבוי נקי (ללא מים) ומזעיק 102/101 ({people_in_room} אנשים בחדר)"
            log_event(room_name, surface, "שריפת חשמל", f"קצר חשמלי בתשתית של {surface}", action)
            alerts.append(f"[{room_name} - {surface}] סכנת חשמל! {action}")

        # ב. שריפה רגילה (ללא קצר חשמלי) -> ערפל מים ממוקד
        elif temp > 55:
            mode = "מהפתחים הפנויים מסביב (עוקף חפץ/רהיט)" if blocked else f"ישירות מפתחי {surface}"
            action = f"מפעיל ערפל מים ממוקד {mode} ב-{room_name} ומזעיק 102/101/100 ({people_in_room} אנשים בחדר)"
            log_event(room_name, surface, "שריפה רגילה (ללא קצר)", f"מוקד חום חיצוני/מכני ב-{surface}", action)
            alerts.append(f"[{room_name} - {surface}] זוהתה שריפה! {action}")

        # ג. מניעה אקטיבית (עומס יתר / התחממות חוטים לפני אש)
        elif wire_temp > 45 or overload:
            action = f"מנתק זרם נקודתי לשקע ב-{surface} ב-{room_name} בלבד (שאר הבית ממשיך לעבוד) + התרעה לחשמלאי"
            log_event(room_name, surface, "מניעה מוקדמת / עומס", f"התחממות חוטים או קפיצת מתח ב-{surface}", action)
            alerts.append(f"[{room_name} - {surface}] מניעה אקטיבית: {action}")

    if alerts:
        return "\n".join(alerts)

    return f"[{room_name}] תקין (360°): כל 6 המשטחים תקינים | {people_in_room} אנשים בחדר."

def scan_entire_house(whole_house, is_missile_alert=False, app_command="AUTO"):
    print("=================================================================")
    print("   HOME OS 360° - סריקה מלאה של כל הבית בזמן אמת")
    print("=================================================================")
    for room_name, room_data in whole_house.items():
        result = scan_360_room(room_name, room_data, is_missile_alert, app_command)
        print(result)

# --- הגדרת כל הבית (אפשר להוסיף כאן כמה חדרים שרוצים!) ---
def default_surfaces():
    return {
        "רצפה":      {"temp": 24, "wire_temp": 22, "short": False, "overload": False, "blocked": False},
        "קיר צפוני": {"temp": 24, "wire_temp": 22, "short": False, "overload": False, "blocked": False},
        "קיר דרומי": {"temp": 24, "wire_temp": 22, "short": False, "overload": False, "blocked": False},
        "קיר מזרחי": {"temp": 24, "wire_temp": 22, "short": False, "overload": False, "blocked": False},
        "קיר מערבי": {"temp": 24, "wire_temp": 22, "short": False, "overload": False, "blocked": False},
        "תקרה":      {"temp": 25, "wire_temp": 23, "short": False, "overload": False, "blocked": False},
    }

my_whole_house = {
    "סלון":       {"people": 2, "gas_level": 0,  "surfaces": default_surfaces()},
    "מטבח":       {"people": 1, "gas_level": 5,  "surfaces": default_surfaces()},
    "חדר שינה 1": {"people": 0, "gas_level": 0,  "surfaces": default_surfaces()},
    "חדר שינה 2": {"people": 1, "gas_level": 0,  "surfaces": default_surfaces()},
    "ממ''ד":      {"people": 0, "gas_level": 0,  "surfaces": default_surfaces()},
    "חדר רחצה":   {"people": 0, "gas_level": 0,  "surfaces": default_surfaces()},
}

# סימולציה של אירועים בחדרים שונים בבית בו-זמנית:
my_whole_house["סלון"]["surfaces"]["קיר צפוני"]["wire_temp"] = 50   # התחממות חוטים בסלון
my_whole_house["מטבח"]["surfaces"]["קיר מזרחי"]["short"] = True     # קצר חשמלי במטבח
my_whole_house["חדר שינה 1"]["surfaces"]["רצפה"]["temp"] = 63        # שריפה רגילה על הרצפה בחדר שינה 1
my_whole_house["חדר שינה 1"]["surfaces"]["רצפה"]["blocked"] = True   # יש שטיח על הרצפה שם

# הפעלת הסריקה על כל הבית:
scan_entire_house(my_whole_house, is_missile_alert=False, app_command="AUTO")

print("\n--- דוח תיבה שחורה מרכזי של כל הבית ---")
for item in black_box_log:
    print(item)
