import customtkinter as ctk
import asyncio as a
import threading as th
from queue import Queue
import requests
from dotenv import load_dotenv
import os
from PIL import Image

sun_ = '☀'
thunder_rain_ = '⛈'
rain_ = '🌧'

load_dotenv()

root = ctk.CTk()

root.geometry('1000x500')
root.title('Python Weather App')

message_queue = Queue()

async def get_info():
    def get_alerts():
        headers = {
            'User-Agent': '(MyWeatherApp/1.0, nathan.mo2005@gmail.com)'
        }
        state_code = 'TX'
        url = f'https://api.weather.gov/alerts/active?area={state_code}'
        response = requests.get(url,headers=headers)
        response.raise_for_status()
        data = response.json()
        alerts = data.get('features', [])
        return alerts
    global corner_image
    key = os.getenv('api_key')
    response = requests.get(key) # type: ignore
    data = response.json()
    current = data['current']
    temp = current['temperature_2m']#
    humidity = current['relative_humidity_2m']#
    feel = current['apparent_temperature']#
    precip = current['precipitation']#
    rain = current['rain']#
    showers = current['showers']#
    snowfall = current['snowfall']
    cover = current['cloud_cover']#
    wind_speed = current['wind_speed_10m']#
    wind_dir = current['wind_direction_10m']#
    ocean_pressure = current['pressure_msl']#
    surface_pressure = current['surface_pressure']#
    uv_index = current['uv_index']
    is_day = bool(current['is_day'])
    text_color = 'black'
    if is_day:
        main.configure(fg_color='#3925e8')
        sunny_day.configure(fg_color='#3e94f7')
        corner_sn.configure(fg_color='#3e94f7')
        wind_stuff.configure(fg_color='#bed4ed')
        corner_ws.configure(fg_color='#bed4ed')
        rain_color = rain_proportional((140,170,120),precip//10)
        rain_color = rgb_to_hex(rain_color)
        precipitation_stuff.configure(fg_color=rain_color)
        weather_alerts.configure(fg_color='#8cb30c')
        change_sun_to()
    else:
        main.configure(fg_color='#032852')
        sunny_day.configure(fg_color='#244e7d')
        corner_sn.configure(fg_color='#244e7d')
        wind_stuff.configure(fg_color='#464a4f')
        corner_ws.configure(fg_color='#464a4f')
        precipitation_stuff.configure(fg_color='#596069')
        text_color = 'white'
        weather_alerts.configure(fg_color='#53690a')
        change_moon_to()
    image_ps = Image.open('rain.png')
    image_corner_ps = ctk.CTkImage(image_ps,size=(100,100))
    corner_image_ps.configure(image=image_corner_ps)
    image_ws = Image.open('wind.png')
    image_corner_ws = ctk.CTkImage(image_ws,size=(100,100))
    corner_image_ws.configure(image=image_corner_ws)
    sunny_day_var.set(value=f'Temperature: {temp}F\nFeel Temperature: {feel}F\nCloud Cover: {cover}\nOcean Pressure: {ocean_pressure}\nUV Index: {uv_index}')
    wind_stuff_var.set(value=f'Wind Speed: {wind_speed}\nWind Direction: {wind_dir}\nHumidity: {humidity}\nSurface Pressure: {surface_pressure}')
    precipitation_stuff_var.set(value=f'Rain: {rain}\nPrecipitation: {precip}\nShowers: {showers}\nSnowfall: {snowfall}')
    change_label_colors(new_color=text_color)
    alerts_list = get_alerts()
    alerts_str = ''
    for alert in alerts_list:
        props = alert['properties']
        area = props.get('areaDesc','Unknown Area')
        headline = props.get('headline','No Headline')
        status = props.get('status','Unknown')
        if status.lower() == 'actual' and area.lower() == 'corpus christi':
            alerts_str += f'{headline}\n'
    if not alerts_str:
        alerts_str = 'No alerts.'
    alerts.configure(text=alerts_str)

def rgb_to_hex(rgb):
    return '#{:02x}{:02x}{:02x}'.format(*rgb)

def rain_proportional(rgb,factor):
    """Changes a color's amount of blue and it's brightness based off of the darken factor."""
    r,g,b = rgb
    return (
        max(0,r),
        max(0,g),
        max(0,min(255, int(b * (2 + factor))))
    )

def change_label_colors(root=root,new_color='Black'):
    """Recursively change the text_color of all CTkLabels"""
    for widget in root.winfo_children():
        if isinstance(widget,ctk.CTkLabel):
            widget.configure(text_color=new_color)
        
        if widget.winfo_children():
            change_label_colors(widget,new_color) # type: ignore

def start_async_loop():
    loop = a.new_event_loop()
    a.set_event_loop(loop)

    loop.run_until_complete(get_info())

def process_queue():
    while not message_queue.empty():
        msg = message_queue.get()
        
    root.after(100,process_queue)

def change_sun_to():
    image = Image.open('sun0.png')
    sun_image = ctk.CTkImage(image,size=(100,100))
    corner_image_sn.configure(image=sun_image)
    root.after(1000,change_sun_back)

def change_sun_back():
    image = Image.open('sun.png')
    sun_image = ctk.CTkImage(image,size=(100,100))
    corner_image_sn.configure(image=sun_image)
    root.after(1000,change_sun_to)

def change_moon_to():
    image = Image.open('moon.png')
    moon_image = ctk.CTkImage(image,size=(100,100))
    corner_image_sn.configure(image=moon_image)
    root.after(1000,change_moon_back)

def change_moon_back():
    image = Image.open('moon0.png')
    moon_image = ctk.CTkImage(image,size=(100,100))
    corner_image_sn.configure(image=moon_image)
    root.after(1000,change_moon_to)

process_queue()

sunny_day_var = ctk.StringVar(value='Loading...')
wind_stuff_var = ctk.StringVar(value='Loading...')
precipitation_stuff_var = ctk.StringVar(value='Loading...')

th.Thread(target=start_async_loop,daemon=True).start()

main = ctk.CTkScrollableFrame(root,width=5000,height=3000,bg_color='blue',fg_color='blue') ; main.pack()

weather_alerts = ctk.CTkFrame(main,height=100) ; weather_alerts.pack(pady=25,ipadx=500,ipady=50)
alerts_title = ctk.CTkLabel(weather_alerts,text='Weather Alerts') ; alerts_title.pack()
alerts = ctk.CTkLabel(weather_alerts,text='Loading...') ; alerts.pack(anchor='center')

sunny_day = ctk.CTkFrame(main,width=800) ; sunny_day.pack(pady=50,ipadx=450,ipady=100)
sd_title = ctk.CTkLabel(sunny_day,text='Nice or not weather',font=('arial',20,'bold')) ; sd_title.pack()
sunny_day_labels = ctk.CTkLabel(sunny_day,textvariable=sunny_day_var) ; sunny_day_labels.pack(expand=True)
corner_sn = ctk.CTkFrame(sunny_day,width=110,height=110) ; corner_sn.pack(anchor='w')
corner_image_sn = ctk.CTkLabel(corner_sn,text='') ; corner_image_sn.pack()

wind_stuff = ctk.CTkFrame(main,width=800) ; wind_stuff.pack(pady=50,ipadx=450,ipady=100)
ws_title = ctk.CTkLabel(wind_stuff,text='Wind Information',font=('arial',20,'bold')) ; ws_title.pack()
wind_stuff_label = ctk.CTkLabel(wind_stuff,textvariable=wind_stuff_var) ; wind_stuff_label.pack(expand=True)
corner_ws = ctk.CTkFrame(wind_stuff,width=110,height=110) ; corner_ws.pack(anchor='w')
corner_image_ws = ctk.CTkLabel(corner_ws,text='') ; corner_image_ws.pack()

precipitation_stuff = ctk.CTkFrame(main,width=800) ; precipitation_stuff.pack(pady=50,ipadx=450,ipady=100)
ps_title = ctk.CTkLabel(precipitation_stuff,text='Precipitation',font=('arial',20,'bold')) ; ps_title.pack()
precipitation_stuff_label = ctk.CTkLabel(precipitation_stuff,textvariable=precipitation_stuff_var) ; precipitation_stuff_label.pack(expand=True)
corner_ps = ctk.CTkFrame(precipitation_stuff,width=110,height=110) ; corner_ps.pack(anchor='w')
corner_image_ps = ctk.CTkLabel(corner_ps,text='') ; corner_image_ps.pack()

root.mainloop()