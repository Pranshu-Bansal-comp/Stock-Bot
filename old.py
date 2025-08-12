import yfinance as yf
import pandas as pd
import datetime as dt
import mplfinance as mpf

def modifier(dataframe: pd.DataFrame, yes: bool = True):
    if yes:
        dataframe.index = pd.to_datetime(dataframe.index)
        dataframe = dataframe[dataframe.index.date < (dt.datetime.now().date() - dt.timedelta(hours=11))]
    try:
        dataframe.drop(['Dividends', 'Stock Splits'], axis=1, inplace=True)
    except:
        pass
    colorlist = []
    volcolorlist = []
    time = []
    percentagee= []
    for i in range(len(dataframe)):
        if dataframe['Open'].iloc[i] < dataframe['Close'].iloc[i]:
            colorlist.append('green')
        elif dataframe['Open'].iloc[i] > dataframe['Close'].iloc[i]:
            colorlist.append('red')
        else:
            colorlist.append('black')

    for i in range(len(dataframe)):
        if dataframe['Close'].iloc[i]>= dataframe['Close'].iloc[i-1]:
            volcolorlist.append('green')
        else:
            volcolorlist.append('red')

    for i in range(len(dataframe)):
        percent=(dataframe['High'].iloc[i]-dataframe['Low'].iloc[i])*100/dataframe['Close'].iloc[i]
        percentagee.append(percent)

    for i in range(len(dataframe)):
        time.append(str(dataframe.index[i].time()))

    dataframe['color'] = colorlist
    dataframe['Volume Color'] = volcolorlist
    dataframe['Time'] = time
    dataframe['Percentage'] = percentagee

    return dataframe


def get_old_data(stock, yes: bool = True, exchange: str = 'NSE'):
    if exchange == 'BSE':
        dat = yf.Ticker(f"{stock}.BO")
    elif exchange == 'NSE' or not exchange:
        dat = yf.Ticker(f"{stock}.NS")
    df = dat.history(period='1mo',interval='15m')
    df2 = dat.history(period='max',interval='1d')
    df = modifier(df,yes)
    df2 = modifier(df2,yes)
    return df,df2
#mpf.plot(df,type='candle'
