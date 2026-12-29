import ipywidgets as widgets
from IPython.display import display, clear_output
from datetime import datetime

# מצב הבית בזמן אמת (כל החדרים)
house_state = {
    "כל הבית (360°)": {"target_temp": 22, "mode": "AUTO", "status": "תקין - סריקת 360° פעילה"},
    "סלון":           {"target_temp": 22, "mode": "AUTO", "status": "תקין | 2 אנשים בחדר"},
    "מטבח":           {"target_temp": 21, "mode": "AUTO", "status": "תקין | חיישן גז וחשמל פעילים"},
    "חדר שינה 1":     {"target_temp": 20, "mode": "AUTO", "status": "תקין | מצב שקט"},
    "חדר שינה 2":     {"target_temp": 21, "mode": "AUTO", "status": "תקין | 1 אדם בחדר"},
    "ממ''ד":          {"target_temp": 22, "mode": "AUTO", "status": "מוכן לחירום - מסנני אוויר תקינים"},
}

alerts_history = []

# רכיבי הממשק (הטאצ'פאד הייעודי שמגיע עם הערכה + האפליקציה בטלפון)
title_html = widgets.HTML(
    "<div style='background:#111827; color:#F9FAFB; padding:15px; border-radius:12px; text-align:right; font-family:Arial;'>"
    "<h2 style='margin:0; color:#38BDF8;'>🏠 HOME OS 360° — טאצ'פאד ואפליקציית שליטה</h2>"
    "<p style='margin:5px 0 0 0; color:#9CA3AF;'>מגיע כחלק מובנה בערכת הבית החכם | סנכרון מלא לאפליקציה בטלפון</p>"
    "</div>"
)

room_selector = widgets.Dropdown(
    options=list(house_state.keys()),
    value="כל הבית (360°)",
    description="בחר אזור:",
    style={'description_width': 'initial'}
)

temp_slider = widgets.IntSlider(
    value=22, min=16, max=30, step=1,
    description="טמפרטורה (°C):",
    style={'description_width': 'initial'}
)

btn_cool = widgets.Button(description="❄️ קירור 360°", button_style="info")
btn_heat = widgets.Button(description="🔥 חימום רצפה וקירות", button_style="warning")
btn_purify = widgets.Button(description="🍃 טיהור ואוורור", button_style="success")
btn_auto = widgets.Button(description="🤖 מצב AI אוטומטי", button_style="")
btn_emergency = widgets.Button(description="🚨 הדמיית חירום / טילים", button_style="danger")
btn_cancel_alarm = widgets.Button(description="✅ ביטול התרעת שווא (15 שנ')", button_style="")

screen_output = widgets.Output()

def refresh_screen(message=""):
    with screen_output:
        clear_output()
        room = room_selector.value
        data = house_state[room]
        print(f"📍 אזור נבחר: {room}")
        print(f"🌡️ טמפרטורה מוגדרת: {data['target_temp']}°C | מצב פעולה: {data['mode']}")
        print(f"📡 סטטוס חיישנים: {data['status']}")
        if message:
            print(f"\n📲 התרעת טאצ'פאד ואפליקציה: {message}")
        if alerts_history:
            print("\n--- 📟 יומן התרעות ותיבה שחורה (אחרונות) ---")
            for log in alerts_history[-4:]:
                print(log)

def set_mode(new_mode, text_desc):
    room = room_selector.value
    t = temp_slider.value
    now = datetime.now().strftime("%H:%M:%S")
    
    if room == "כל הבית (360°)":
        for r in house_state:
            house_state[r]["mode"] = new_mode
            house_state[r]["target_temp"] = t
    else:
        house_state[room]["mode"] = new_mode
        house_state[room]["target_temp"] = t
        
    msg = f"[{now}] {room}: {text_desc} ({t}°C)"
    alerts_history.append(msg)
    refresh_screen(msg)

def trigger_emergency(_):
    now = datetime.now().strftime("%H:%M:%S")
    for r in house_state:
        house_state[r]["mode"] = "EMERGENCY LOCKDOWN"
        house_state[r]["status"] = "אטום! על-לחץ וסינון אוויר פעילים"
    msg = f"[{now}] 🚨 חירום! כל פתחי ה-360° נאטמו, סינון אוויר בממ''ד פועל + נשלח דיווח ל-100/101/102."
    alerts_history.append(msg)
    refresh_screen(msg)

def cancel_alarm(_):
    now = datetime.now().strftime("%H:%M:%S")
    for r in house_state:
        house_state[r]["mode"] = "AUTO"
        house_state[r]["status"] = "תקין - בוטלה התרעת שווא"
    msg = f"[{now}] ✅ המשתמש אישר בטאצ'פאד/אפליקציה שהכל תקין — קריאת החירום בוטלה."
    alerts_history.append(msg)
    refresh_screen(msg)

btn_cool.on_click(lambda _: set_mode("COOL_360", "מזרים אוויר קר מהפתחים הנסתרים בקירות"))
btn_heat.on_click(lambda _: set_mode("HEAT_360", "מפעיל חימום תת-רצפתי והיקפי"))
btn_purify.on_click(lambda _: set_mode("AIR_PURIFY", "מפעיל טיהור אוויר והכנסת חמצן מסונן"))
btn_auto.on_click(lambda _: set_mode("AUTO", "חזר למצב AI אוטומטי חסכוני"))
btn_emergency.on_click(trigger_emergency)
btn_cancel_alarm.on_click(cancel_alarm)
room_selector.observe(lambda _: refresh_screen(), names='value')
temp_slider.observe(lambda _: set_mode(house_state[room_selector.value]["mode"], "עודכנה טמפרטורה"), names='value')

controls_row1 = widgets.HBox([room_selector, temp_slider])
controls_row2 = widgets.HBox([btn_cool, btn_heat, btn_purify, btn_auto])
controls_row3 = widgets.HBox([btn_emergency, btn_cancel_alarm])

display(title_html, controls_row1, controls_row2, controls_row3, screen_output)
refresh_screen("הטאצ'פאד הייעודי והאפליקציה מחוברים למערכת הבית.")
