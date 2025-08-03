import pandas as pd
import numpy as np 

from bokeh.io import curdoc
from bokeh.layouts import row, column
from bokeh.models import ColumnDataSource
from bokeh.models.widgets import PreText, Select
from bokeh.plotting import figure

import StocksUtils as su 
import PredictionModels as pm
import ProphetPredictionModel as ppm

from bokeh.io import output_file, show
from bokeh.layouts import widgetbox
from bokeh.models.widgets import TextInput


### Some globals to be usedss
global _tickerSymbol_
global _forecastPeriod_
global _dpDF_
global _predDF_
global _chartSource_ 
global _predSource_
global _priceChartPlot_ 
global _confScoreText_ 
global _confScore_ 


_tickerSymbol_ = "TRI"
_forecastPeriod_ = 10
_confScoreText_ = "Model Confidence Score: "
_confScore_ = "NA"


def updateChart(cdf1, cdf2):
	global _chartSource_, _predSource_

	cds1, cds2 = su.buildPriceChartDataSources(cdf1, cdf2)
	_chartSource_.data = cds1.data
	_predSource_.data = cds2.data 

	return cds1, cds2 


##### Let us setup a widget to take in the Ticker Symbol

tickerSymbolWidget = TextInput(value="TRI", title="Ticker Symbol:")

def tickerSymbolHandler(attr, old, new):
	global _tickerSymbol_
	global _predSource_
	global _chartSource_
	global _predDF_
	global _dpDF_
	global _confScore_
	global _confScoreText_
	global _confScoreWidget_ 
	global _priceChartPlot_

	print("Previous Symbol: " + old)
	print("Updated Symbol: " + new)
	newVal = new.upper()

	if newVal != _tickerSymbol_:
		_tickerSymbol_ = newVal
		print("Ticker Symbol updated to ", _tickerSymbol_)
		_dpDF_ = su.getDailyPriceDF(_tickerSymbol_)
		_dpDF_ = _dpDF_[["DATE","CLOSE"]]
		_predDF_, _confScore_ = pm.getFuturePrices(_dpDF_,_forecastPeriod_)



		#### Let us update the confidence score widget
		_confScoreWidget_.text = _confScoreText_ + str(_confScore_)

		#### Let us get the new data sources for the charts
		updateChart(_dpDF_, _predDF_)

		### Let us also update the title for the plot
		_priceChartPlot_.title.text = _tickerSymbol_+" Historic & Future Prices"
		

tickerSymbolWidget.on_change("value", tickerSymbolHandler)



###### Let us set up a Widget to take in the Forecast Period
forecastPeriodWidget = TextInput(value="10", title="Forecast Period:")

def forecastPeriodHandler(attr, old, new):
	global _forecastPeriod_
	global _predSource_
	global _dpDF_
	global _predDF_

	global _confScore_
	global _confScoreText_
	global _confScoreWidget_ 

	print("Previous Period: " + old)
	print("Updated Period: " + new)
	newVal = int(new)

	if newVal != _forecastPeriod_ :
		_forecastPeriod_ = newVal
		print("_forecastPeriod_ updated to ", _forecastPeriod_)
		_predDF_,_confScore_ = pm.getFuturePrices(_dpDF_,_forecastPeriod_)


		#### Let us update the confidence score widget
		_confScoreWidget_.text = _confScoreText_ + str(_confScore_)

		### Letus update the chart
		updateChart(_dpDF_, _predDF_)

   
forecastPeriodWidget.on_change("value", forecastPeriodHandler)


#### The below widget displays the Prediction Confidence Score
from bokeh.models.widgets import PreText
_confScoreWidget_ = PreText(text=_confScoreText_+_confScore_)



# set up layout
global _predTableWidget_ 

def buildPredictionTable():

	from bokeh.models.widgets import DataTable, TableColumn

	global _predTableWidget_ 
	global _predSource_

	columns = [
        TableColumn(field="DATE", title="Date"),
        TableColumn(field="VALUE1", title="Predicted Price"),
    ]
	_predTableWidget_ = DataTable(source=_predSource_, columns=columns, width=300, height=300)




### Now let us setup the initial chart 
### Here are the steps to do that
### First get the stock price
### Use that to creat the ColumnDataSource
### Then use that source to actually build the chart
### We will do that in the initialize routine

def initialize():

	global _tickerSymbol_
	global _forecastPeriod_
	global _dpDF_
	global _chartSource_ 
	global _priceChartPlot_ 
	global _predDF_ 
	global _predSource_

	global _confScore_
	global _confScoreText_
	global _confScoreWidget_ 


	_tickerSymbol_ = "TRI"
	_forecastPeriod_ = 10
	_dpDF_ = su.getDailyPriceDF(_tickerSymbol_)
	print("Loaded Price File")
	_dpDF_ = _dpDF_[["DATE","CLOSE"]]
	print(_dpDF_.head())

	_predDF_, _confScore_ = pm.getFuturePrices(_dpDF_,_forecastPeriod_)
	

	#### Let us update the confidence score widget
	_confScoreWidget_.text = _confScoreText_ + str(_confScore_)

	print(_predDF_.head())


	cds1, cds2 = su.buildPriceChartDataSources(_dpDF_, _predDF_)

	_priceChartPlot_, _chartSource_,_predSource_ = su.buildPriceChart(cds1,cds2,chart_title=_tickerSymbol_+" Historic & Future Prices")
	

	buildPredictionTable()

initialize()





widgets = column(tickerSymbolWidget,forecastPeriodWidget,_confScoreWidget_)
#charts = column(_chartPlot_,_predPlot_)
main_row = row(widgets,_priceChartPlot_,_predTableWidget_)
#series = column(ts1, ts2)
layout = column(main_row)


curdoc().add_root(layout)
curdoc().title = "Stock Price Prediction"
