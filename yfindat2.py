import time
from collections import defaultdict
from multiprocessing import Process, Queue
from threading import Thread
import os
import pandas as pd
from classlogic1 import Logic
from old import get_old_data

datdict = defaultdict(lambda: {'15MINDATA': pd.DataFrame()})
logicdict = {
    '15min': defaultdict()
}

stocks = ['HAL', 'INFY', 'TATAMOTORS','ELCIDIN_BSE', 'HEROMOTOCO', 'CMSINFO','OFSS','ARE&M']

def definer(stock):
    if '_' in stock:
        exchange = stock.split('_')[1]
        stock = stock.split('_')[0]
    else:
        exchange = 'NSE'
    d15, d1 = get_old_data(stock, False, exchange)
    datdict[stock]['15MINDATA'] = d15
    datdict[stock]['1DAYDATA'] = d1
    logicdict['15min'][stock] = Logic(stock, d15)
    #logicdict['1day'][stock] = Logic(stock, d1)
    return stock
    print(stock,'stock')


for i,stock in enumerate(stocks):
    x=definer(stock)
    stocks[i] = x

batches = [stocks[i:i+8] for i in range(0, len(stocks), 8)]

def run(logic: Logic, Leve:str='Daywise'):
    try:
        print(f'{Leve} PID:', os.getpid(), logic.stock)
        # Step 1: order_detect
        Thread(target=logic.order_detect).start()

        def bread(): logic.ppoint(Leve)

        # Step 2: indicators
        indicators = [logic.macdfxn, logic.Moving_average, logic.band, logic.rsifxn, logic.adx, bread]
        threads = [Thread(target=f) for f in indicators]
        for t in threads: t.start()
        for t in threads: t.join()

        # Step 3: Buy/Sell
        buy_result = [False]
        sell_result = [False]

        def check_buy(): buy_result[0] = logic.buy(Leve)
        def check_sell(): sell_result[0] = logic.sell(Leve)
        def check_limits(): logic.limits(Leve)

        t_buy = Thread(target=check_buy)
        t_sell = Thread(target=check_sell)
        t_limits = Thread(target=check_limits)
        t_buy.start(); t_sell.start(); t_limits.start()
        t_buy.join(); t_sell.join(); t_limits.join()
        time.sleep(60)

        definer(logic.stock)
    except Exception as e:
        print(e)

if __name__ == '__main__':
    while True:
        for batch in batches:
            processes = []

            # Step 1: Start daywise processes
            for stock in batch:
                for exp in logicdict.keys():
                    p = Process(target=run, args=(logicdict[exp][stock], exp))
                    processes.append(p)
                    p.start()

            for p in processes:
                p.join()

