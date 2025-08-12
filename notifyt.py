from plyer import notification
from pygame import mixer
import time

mixer.init()
sound = mixer.Sound('alarm.mp3')

def buy_notif(boolean,stock,notes):
    if boolean:
        notification.notify(
            title=f'Buy {stock}',
            message=f'{stock} {notes} buying candle pattern show kar raha hai. Check karo',
            app_icon="C://My work drive!!!!!!!!!//Python Projects//stocks//Code//icon.ico",
            timeout=1
        )
        sound.play()
        time.sleep(2)
        sound.stop()

def sell_notif(boolean,stock,notes):
    if boolean:
        notification.notify(
            title=f'Sell {stock}',
            message=f'{stock} {notes} selling candle pattern show kar raha hai. Check karo',
            app_icon="C://My work drive!!!!!!!!!//Python Projects//stocks//Code//icon.ico",
        )
        sound.play()
        time.sleep(2)
        sound.stop()
