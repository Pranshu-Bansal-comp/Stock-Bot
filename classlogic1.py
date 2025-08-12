from old import *
from scipy import stats
from collections import defaultdict
from transformers import pipeline
from notifyt import *
import pandas_ta as tap

def returns(data):
    return data

class Logic:

    def __init__(self,stock,initdata : pd.DataFrame = None):
        self.notiflimit = True
        self.rx = []
        self.notif3 = True
        self.notif2 = True
        self.pert = 0
        self.lowerband = None
        self.upperband = None
        self.midband = None
        self.bandf = pd.DataFrame()
        self.tr_smooth = None
        self.mdm = None
        self.pdms = None
        self.adxx = {
            '+DI':None,
            '-DI':None,
            'DX':None,
            'ADX':None
        }
        self.dm = {
            '+DM':None,
            '-DM':None,
        }
        self.new_loss = None
        self.new_change = None
        self.new_gain = None
        self.macdhist = None
        self.tr = None
        self.pipe = pipeline("text-classification", model="ProsusAI/finbert")
        self.rsil = []
        self.rsi = 0
        self.rs = 0
        self.avg_loss = 0
        self.avg_gain = 0
        self.closedf = pd.DataFrame()
        self.change = pd.DataFrame()
        self.gain = pd.DataFrame()
        self.loss = pd.DataFrame()
        self.pcc2 = pd.DataFrame()
        self.wsum = 0
        self.movavgpre = {
            '3MVA':[],
            '6MVA':[],
            '50MVA':[],
            '200MVA':[],
        }
        self.percentage = 0
        self.movavg = {
            '4MVA':pd.DataFrame(),
            '8MVA':pd.DataFrame(),
            '50MVA':pd.DataFrame(),
            '200MVA':pd.DataFrame(),
        }
        self.stock = stock
        self.datanase = pd.DataFrame()
        self.Volmax = pd.Series()
        self.lowmin = pd.Series()
        self.stockdict = defaultdict(None,returns({
                                         "RELIANCE":'',
                                         "TCS":'',
                                         "INFY":"",
                                         'HAL':"",
                                         'HEROMOTOCO':"",
                                         'TATAMOTORS':"",
                                         'DIXON':"",
                                         'OFSS':""
                                     }))
        self.subset2 = pd.DataFrame()
        self.sentiscore = 0
        self.SlopeSign = pd.DataFrame()
        self.orderpower = ""
        self.pcc = pd.DataFrame()
        self.database=pd.DataFrame(columns=['Open','High','Low','Close','Volume','color','Volume Color','Time'])
        self.pricelist = []
        self.getdata = pd.DataFrame()
        self.Ohlc = {
            'Open':0,
            'High':0,
            'Low':0,
            'Close':0,
            'Volume':0,
            'Volume Color':'',
            'color':'',
            'Time':''
        }
        self.Time = []
        self.fastema = 0
        self.slowema = 0
        self.macd = None
        self.signalmacd = None
        self.histpgram = None
        self.triangle_info = {}
        self.seb={}
        self.subset = pd.DataFrame()
        self.notif_signal = {
            'RSI':False,
            'Band':False,
            'MACD':False,
            'ADX':False,
            'MA':False,
            'ETC':False,
            'Pivot':False
        }
        self.tick={}
        self.order = ''
        self.slope = pd.DataFrame()
        self.old = pd.DataFrame()
        self.tickdf = pd.DataFrame(columns=['last_price','exchange_timestamp'])
        self.signals = {
            'T':True,
            'T2':True,
            'D':True,
            'D2':True
        }
        self.dip_info = {}
        self.lows = pd.DataFrame(columns=['Low'])
        self.sentiment = ''
        self.sentidict = {
            -1:'Panic',-0.833:'Fear',
            -0.667:'Anxiety',-0.5:'Complacency',
            -0.333:'Denail',-0.167:'Bind',
            0:'Neutral',0.125:'Despair',
            0.25:'Disbelief',0.375:'Cautious',
            0.5:'Optimism',0.625:'Enthusiasm',
            0.75:'Greed', 0.875:'FOMO',
            1:'Mania'
        }
        self.SlopeSign = pd.Series(dtype=int)
        self.Voldf = pd.DataFrame(columns=['Volume'])
        self.Volume = 0
        self.signalold = True
        if initdata is not None:
            self.database = pd.concat([self.database,initdata],ignore_index=True)


    def order_detect(self):
        if len(self.database)>4:
            self.slope = self.database['High'].rolling(3).apply(lambda x: stats.linregress(range(len(x)),x).slope)
            self.pcc = self.database['High'].rolling(15).apply(lambda x: stats.pearsonr(range(len(x)),x)[0])
            self.pcc = self.pcc.dropna()
            self.slope = self.slope.dropna()
            print('slope=',self.slope.iloc[-1])
            print('pcc=',self.pcc.iloc[-1])
            if len(self.slope)>1 and len(self.pcc)>1:
                if self.slope.iloc[-1] > 0:
                    print('+')
                    if self.pcc.iloc[-1] > 0:
                        print('++')
                        self.order = 'Ascending'
                        if self.pcc.iloc[-1] > 0.2:
                            self.orderpower = "Strong"
                        else:
                            self.orderpower = "Weak"
                    else:
                        print('+-')
                        self.order = 'Confusing'
                        print('order=',self.order)
                elif self.slope.iloc[-1] < 0:
                    if self.pcc.iloc[-1] < 0:
                        self.order = 'Descending'
                        if self.pcc.iloc[-1]  < -0.2:
                            self.orderpower = "Strong"
                        else:
                            self.orderpower = "Weak"
                    else:
                        self.order = 'Confusing'
                else:
                    self.order = 'Sideways'


    def Moving_average(self):
        self.movavg['3MVA'] = self.database['Close'].ewm(3).mean()
        self.movavg['6MVA'] = self.database['Close'].ewm(6).mean()
        self.movavg['50MVA'] = self.database['Close'].ewm(50).mean()
        self.movavg['200MVA'] = self.database['Close'].ewm(200).mean()
        self.notif_signal['MA'] = True


    def rsifxn(self):
        self.change = self.database['Close'].diff(1)
        if len(self.change)==14 or len(self.rsil)==0:
            self.gain = self.change[self.change>0]
            self.loss = abs(self.change[self.change<0])
            self.avg_gain = self.gain.mean()
            self.avg_loss = self.loss.mean()
            self.rs = self.avg_gain/self.avg_loss
            self.rsi = 100 - (100/(1+self.rs))
            self.rsil.append(self.rsi.item())
            self.change = pd.DataFrame()
        if len(self.change)>14 and len(self.rsil)>0:
            self.new_change = self.change.iloc[-1]
            if self.new_change>0:
                self.new_gain = self.new_change
                self.new_loss = 0
            elif self.new_change<0:
                self.new_loss = abs(self.new_change)
                self.new_gain = 0
            self.avg_gain = (self.avg_gain * 13 + self.new_gain) / 14
            self.avg_loss = (self.avg_loss * 13 + self.new_loss) / 14
            self.rs = self.avg_gain/self.avg_loss
            self.rsi = 100 - (100/(1+self.rs))
            self.rsil.append(self.rsi.item())
            self.change = pd.DataFrame()
        self.notif_signal['RSI'] = True


    def macdfxn(self):
        self.fastema = self.database['Close'].ewm(span=12).mean()
        self.slowema = self.database['Close'].ewm(span=26).mean()
        self.macd = self.fastema - self.slowema
        self.signalmacd = self.macd.ewm(span=9).mean()
        self.macdhist = self.macd - self.signalmacd
        self.notif_signal['MACD'] = True


    def adx(self):
        self.tr = pd.concat([self.database['High'] - self.database['Low'],abs(self.database['High'] - self.database['Close'].shift(1)),abs(self.database['Low'] - self.database['Close'].shift(1))],axis=1).max(axis=1)
        self.dm['+DM'] = self.database['High'].diff(1)
        self.dm['-DM'] = self.database['Low'].diff(1)
        self.dm['+DM'] = self.dm['+DM'].where((self.dm['+DM'] > self.dm['-DM']) & (self.dm['+DM'] > 0), 0.0)
        self.dm['-DM'] = self.dm['-DM'].where((self.dm['-DM'] > self.dm['+DM']) & (self.dm['-DM'] > 0), 0.0)
        self.tr_smooth = self.tr.rolling(window=14).sum()
        self.pdms = self.dm['+DM'].rolling(window=14).sum()
        self.mdm = self.dm['-DM'].rolling(window=14).sum()

        # +DI and -DI
        self.adxx['+DI'] = 100 * (self.pdms / self.tr_smooth)
        self.adxx['-DI'] = 100 * (self.mdm / self.tr_smooth)

        # DX and ADX
        self.adxx['DX'] = 100 * abs(self.adxx['+DI'] - self.adxx['-DI']) / (self.adxx['+DI'] + self.adxx['-DI'])
        self.adxx['ADX'] = self.adxx['DX'].rolling(window=14).mean()
        self.notif_signal['ADX'] = True


    def band(self):
        self.bandf = tap.bbands(self.database['Close'],length=20,std=2)
        self.midband = self.bandf.pop('BBM_20_2.0')
        self.upperband = self.bandf.pop('BBU_20_2.0')
        self.lowerband = self.bandf.pop('BBL_20_2.0')
        self.notif_signal['Band'] = True
        print(f'midband={self.midband.iloc[-1]},upperband={self.upperband.iloc[-1]},lowerband={self.lowerband.iloc[-1]}')


    def sentiement(self,news):
        scoredict = self.pipe(news)[0]
        if scoredict['label'] == 'positive':
            self.sentiscore += scoredict['score']
        elif scoredict['label'] == 'negative':
            self.sentiscore -= scoredict['score']
        else:
            pass

        for senti in self.sentidict.keys():
            if self.sentiscore > self.sentidict[senti]:
                self.sentidict[senti] = self.sentiment


    def ppoint(self, wise: str = 'daywise'):
        self.datanase=self.database.copy()
        self.datanase.drop(['Volume','color','Volume Color'],axis=1)
        self.pp=(self.datanase['High']+self.datanase['Low']+self.datanase['Close'])/3
        self.r1=self.pp*2-self.datanase['Low']
        self.s1=self.pp*2-self.datanase['High']
        self.r2=self.pp-self.datanase['Low']+self.datanase['High']
        self.s2=self.pp+self.datanase['Low']-self.datanase['High']
        self.r3=(self.pp-self.datanase['Low'])*2 + self.datanase['High']
        self.s3=(self.pp-self.datanase['High'])*2 + self.datanase['Low']
        print(f'pivot point={self.pp.iloc[-1]}')
        print(f'r1={self.r1.iloc[-1]}')
        print(f's1={self.s1.iloc[-1]}')
        print(f'r2={self.r2.iloc[-1]}')
        print(f's2={self.s2.iloc[-1]}')
        print(f'r3={self.r3.iloc[-1]}')
        print(f's3={self.s3.iloc[-1]}')
        self.notif_signal['Pivot'] = True


    def buy(self,time):
        self.notif_signal['ETC'] = True
        print('self order=',self.order)
        print(self.notif_signal)
        if self.database['color'].iloc[-1] == 'green':
            if self.database['Percentage'].iloc[-1] >= 1.1:
                buy_notif(self.notif_signal['Band'],self.stock,f'Percentage {time}')
        if self.order == 'Ascending':
            buy_notif(self.notif_signal['ETC'],self.stock,f'Ascending{time}')
            self.notif_signal['ETC'] = False
            return True
        if self.database['Low'].iloc[-2] <= self.lowerband.iloc[-1] or self.database['Low'].iloc[-1] <= self.lowerband.iloc[-1]:
            if self.database['color'].iloc[-1] == 'green':
                self.buybse=self.database.loc[self.database['color'] == 'red']
                print('reds',self.buybse)
                if self.buybse['Low'].iloc[-1] < self.database['Low'].iloc[-1]:
                    buy_notif(self.notif_signal['Band'], self.stock, f'Bollinger Band Strong {time}')
                    self.notif_signal['Band'] = False
                    self.notif_signal['ETC'] = False
                    return True

        if self.rsil[-1] <= 30:
            buy_notif(self.notif_signal['RSI'], self.stock, f'RSI{time}')
            self.notif_signal['RSI'] = False
            print('rsi',self.rsil)
            return True

        if self.database['High'].iloc[-1]>=self.upperband.iloc[-1]:
            self.pcc = self.database['Close'].rolling(15).apply(lambda x: stats.pearsonr(range(len(x)),x)[0])
            if self.pcc.iloc[-1] <= 0.1:
                buy_notif(self.notif_signal['Band'],self.stock,f'Bollinger Band Sideways {time}')
                self.notif_signal['Band'] = False
                return True

        if self.database['Low'].iloc[-3]<=self.lowerband.iloc[-3]:
            if self.database['High'].iloc[-1]>self.database['High'].iloc[-2]:
                buy_notif(self.notif_signal['Band'],self.stock,f'Bollinger Band Rising{time}')
                return True

        """if self.database['Low'].iloc[-1] <= self.s1.iloc[-1]:
            self.base = self.database.iloc[-10:]
            self.s1score = 0
            self.s2score = 0
            self.s3score = 0
            self.ssi = ''

            for i in range(len(self.base)):
                if self.base['Low'].iloc[i] == self.s1.iloc[-1]:
                    self.s1score += 1
                elif self.s1.iloc[-1] > self.base['Low'].iloc[i] == self.s2.iloc[-1]:
                    self.s2score += 1
                elif self.s2.iloc[-1] > self.base['Low'].iloc[i] == self.s3.iloc[-1]:
                    self.s3score += 1
                else:
                    self.ssi = 'Fall'
                    break
            if self.s1score>=2:
                buy_notif(self.notif_signal['Band'],self.stock,f'Support 1{time}')
            elif self.s2score>=2:
                buy_notif(self.notif_signal['Band'],self.stock,f'Support 2{time}')
            elif self.s3score>=2:
                buy_notif(self.notif_signal['Band'],self.stock,f'Support 3{time}')
            elif self.ssi == 'Fall':
                print('pass')

            return None"""
        return None


    def sell(self,time):
        if self.database['High'].iloc[-2]>=self.upperband.iloc[-1]:
            sell_notif(self.notif_signal['Band'],self.stock,f'Bollinger Band Weak {time}')
            if self.database['color'].iloc[-1] == 'red':
                self.pert = 1-(self.database['Open'].iloc[-1]/self.database['Close'].iloc[-1])
                if self.pert>=0.01:
                    sell_notif(self.notif_signal['Band'],self.stock,f'Bollinger Band Strong {time}')
                    self.notif_signal['Band'] = False
                    self.notif_signal['ETC'] = False
                    return True
        if self.rsil[-1]>70:
            sell_notif(True,self.stock,f'RSI{time}')
            self.notif_signal['RSI'] = False

        """if self.database['High'].iloc[-1] >= self.r1.iloc[-1]:
            sell_notif(self.notif_signal['Pivot'],self.stock,f'Pivot Point{time}')
            self.base = self.database.iloc[-10:]
            self.r1score = 0
            self.r2score = 0
            self.r3score = 0
            self.rsin = ''

            for i in range(len(self.base)):
                if self.base['High'].iloc[i] == self.r1.iloc[-1]:
                    self.s1score += 1
                elif self.r1.iloc[-1] > self.base['High'].iloc[i] == self.r2.iloc[-1]:
                    self.s2score += 1
                elif self.r2.iloc[-1] > self.base['High'].iloc[i] == self.r3.iloc[-1]:
                    self.s3score += 1
                else:
                    self.rsin = 'Fall'
                    break
            if self.r1score >= 2:
                sell_notif(self.notif_signal['Band'], self.stock, f'Support 1{time}')
            elif self.r2score >= 2:
                sell_notif(self.notif_signal['Band'], self.stock, f'Support 2{time}')
            elif self.r3score >= 2:
                sell_notif(self.notif_signal['Band'], self.stock, f'Support 3{time}')
            elif self.rsin == 'Fall':
                print('pass')
                self.notif_signal['Pivot'] = False"""
        if self.database['Low'].iloc[-2]<=self.lowerband.iloc[-1]:
            self.pcc = self.database['Close'].rolling(15).apply(lambda x: stats.pearsonr(range(len(x)),x)[0])
            if self.pcc.iloc[-1] >= -0.1:
                sell_notif(self.notif_signal['Band'],self.stock,f'Bollinger Band Sideways {time}')
            return True
        if self.database['color'].iloc[-1] == 'red':
            if self.database['Percentage'].iloc[-1] >= 1.1:
                sell_notif(self.notif_signal['Band'],self.stock,f'Percentage{time}')
        return None


    def limits(self, time):
        print(self.notif3)
        if self.database['High'].iloc[-1] > self.upperband.iloc[-1]:
            self.rx = [self.r1,self.r2,self.r3]
            if self.notif3:
                for i in self.rx:
                    if self.database['High'].iloc[-i] >= i.iloc[-1]:
                        sell_notif(self.notif_signal['Band'],self.stock,f'Limit{time}')
                        self.notiflimit = False
                        self.notif2 = True

            else:
                sell_notif(self.notif_signal['Band'],self.stock,f'Limit{time}')
                self.notif3 = False
            if not self.notiflimit:
                if self.database['High'] >= self.movavg['200MVA'].iloc[-1]:
                    sell_notif(self.notif_signal['Band'],self.stock,f'Limit{time}')
                    self.notiflimit = True
                    self.notif2 = True

            if self.notif2:
                if self.database['Low'].iloc[-1] <= self.movavg['40MVA'].iloc[-1]:
                    buy_notif(self.notif_signal['Band'],self.stock,f'Limit{time}')
                    self.notiflimit = False
                    self.notif3 = False


