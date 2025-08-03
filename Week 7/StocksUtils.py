import pandas as pd 
import numpy as numpy

### Function to generate the file name based on the symbol
### Essentially it returns a string in the following format
### <symbol><yyyy-mm-dd>.csv
def getFileName(symbol):
    from datetime import datetime
    today = datetime.date(datetime.now())
    
    file_name = symbol+str(today)+".csv"
    
    return file_name


### Function to check if a file exists
### Returns True if the file exists
### Else False
### Note: Full path of the file needs to be specified
def checkFileExists(file_name):
    import os
    
    if os.path.isfile(file_name):
        #print(file_name+" exists")
        return True
    else:
        #print(file_name+" does not exist")
        return False

##### This function gets the daily pricing info from Alpha Vantage
##### The file is downloaded only once in a day
##### If the function is called the second time, it returns the
##### already downloaded data.
##### The input: Ticker Symbol
##### THe output: Dataframe with the daily price info

def getDailyPriceDF(symbol,period='full'):
    
    ## We will be using the following names for the columns
    cols = ["DATE","OPEN","HIGH","LOW","CLOSE","VOLUME"]
    
    ## First, let us check if we have already downloaded data available
    ## The data will be available in a file
    
    file_name = getFileName(symbol)
    dir_path = "./"
    full_path = dir_path + file_name
    if checkFileExists(full_path):
        print("File "+full_path+" exists")
        print("Loading data from the file")
        df = pd.read_csv(full_path)
        
    else:
        print("File "+full_path+" does not exist")
        print("Downloading from Alpha Vantage")
        
        my_alpha_vantage_key = "XXXXXXXXXXXXXXXX"
        from alpha_vantage.timeseries import TimeSeries
        ts = TimeSeries(key=my_alpha_vantage_key, output_format='pandas')
        df, meta_data = ts.get_daily(symbol=symbol,outputsize=period)
        
    
        ## We will also store it into a file for future usage
        df.to_csv(file_name)
        
        # We will re-read the dataframe from file
        df = pd.read_csv(full_path)
        cols = ["DATE","OPEN","HIGH","LOW","CLOSE","VOLUME"]
        df.columns = cols
    
    df.columns = cols
    return df.copy()
    
    

def buildPriceChartDataSources(df1, df2):
	from bokeh.models import ColumnDataSource
	cdf1 = df1.copy()    
	cdf1.index = pd.to_datetime(cdf1.DATE)
	cdf1.index.name = 'Date'
	cdf1.sort_index(inplace=True)

	cdf2 = df2.copy()    
	cdf2.index = pd.to_datetime(cdf2.DATE)
	cdf2.index.name = 'Date'
	cdf2.sort_index(inplace=True)

	cols = ['DATE','VALUE1']
	cdf1.columns = cols
	cdf2.columns = cols 

	### Let us concatenate cdf1 & cdf2
	### Now this data frame will have both actual prices and predicted dates & prices
	cdf1 = pd.concat([cdf1,cdf2])

	cds1 = ColumnDataSource(cdf1)
	cds2 = ColumnDataSource(cdf2)

	return cds1, cds2 


def buildPriceChart(cds1, cds2, chart_title = "Time Series Chart",legend='Price'):
    
    ### Let us visualize the data that we got
    import warnings
    warnings.filterwarnings('ignore')
    from bokeh.plotting import figure
    from bokeh.models import HoverTool
    import datetime

    source1 = cds1
    source2 = cds2

    TOOLS = 'crosshair,save,pan,box_zoom,reset,wheel_zoom,hover'
    p = figure(title=chart_title, y_axis_type="linear",x_axis_type='datetime', \
               tools = TOOLS, plot_width=1000, plot_height=300)

    p.line('Date','VALUE1', source=source1,  line_color='green', line_width = 4)
    p.line('Date','VALUE1', source=source2,  line_color='red', line_width = 4)
    p.circle('Date','VALUE1', source=source1,  color='blue', size = 2,alpha=0.1)

    
    p.yaxis.axis_label = 'Price'
    p.xaxis.axis_label = 'Date'

    p.xgrid.minor_grid_line_color = 'black'
    p.xgrid.minor_grid_line_alpha = 0.1
    p.ygrid.minor_grid_line_color = 'black'
    p.ygrid.minor_grid_line_alpha = 0.1
    
    p.background_fill_color = "beige"
    p.background_fill_alpha = 0.85

    p.outline_line_width = 7
    p.outline_line_alpha = 0.3
    p.outline_line_color = 'black'



    p.select_one(HoverTool).tooltips = [
    ('Date', '@DATE'),(legend, '@VALUE1')
    ]

    return p, source1, source2 

    



##### This function takes a data frame and returns a ColumnDataSource object
##### Input: Dataframe with at least 3 columns. 
######.      First column should be named "DATE" and have dates as strings
######.      Second and Third columns should have float or int values
###### Output: Returns a ColumnDataSource with three columns: "DATE", "VALUE1" and "VALUE2"

def buildTwoValueTimeSeriesDataSource(df):
    from bokeh.models import ColumnDataSource
    tsdf = df.copy()    
    tsdf.index = pd.to_datetime(tsdf.DATE)
    tsdf.index.name = 'Date'
    tsdf.sort_index(inplace=True)
    
    cols = ['DATE','VALUE1','VALUE2']
    tsdf.columns = cols
    return ColumnDataSource(tsdf)
    



###### This function takes a ColumnDataSource and builds a chart
###### Input: ColumnDataSource - With three columns "DATE", "VALUE1" and "VALUE2"
######        chart_title for the Chart - String
######        legend1  for the chart - String
######        legend2  for the chart - String
###### Output: Bokeh figure - plot object

def buildTimeSeriesChart(cds, chart_title = "Time Series Chart",legend='Value',color='red'):
    
    ### Let us visualize the data that we got
    import warnings
    warnings.filterwarnings('ignore')
    from bokeh.plotting import figure
    from bokeh.models import HoverTool
    import datetime

    chart_source = cds

    TOOLS = 'crosshair,save,pan,box_zoom,reset,wheel_zoom,hover'
    p = figure(title=chart_title, y_axis_type="linear",x_axis_type='datetime', \
               tools = TOOLS, plot_width=1000, plot_height=300)

    p.line('Date','VALUE1', source=chart_source, legend=legend, line_color=color, line_width = 3)

    
    p.yaxis.axis_label = 'Price'
    p.xaxis.axis_label = 'Date'

    p.select_one(HoverTool).tooltips = [
    ('Date', '@DATE'),(legend, '@VALUE1')
    ]

    return p, chart_source



###### This function takes a ColumnDataSource and builds a chart
###### Input: ColumnDataSource - With three columns "DATE", "VALUE1" and "VALUE2"
######        chart_title for the Chart - String
######        legend1  for the chart - String
######        legend2  for the chart - String
###### Output: Bokeh figure - plot object

def buildTwoValueTimeSeriesChart(cds, chart_title = "Two Values Chart",legend1='Value 1',legend2='Value 2'):
    
    ### Let us visualize the data that we got
    import warnings
    warnings.filterwarnings('ignore')
    from bokeh.plotting import figure
    from bokeh.models import HoverTool
    import datetime

    chart_source = cds

    TOOLS = 'crosshair,save,pan,box_zoom,reset,wheel_zoom,hover'
    p = figure(title=chart_title, y_axis_type="linear",x_axis_type='datetime', \
               tools = TOOLS, plot_width=1000, plot_height=600)

    p.line('Date','VALUE1', source=chart_source, legend=legend1, line_color="red", line_width = 3)
    p.line('Date','VALUE2', source=chart_source, legend=legend2, line_color="blue", line_width = 3)
    
    p.yaxis.axis_label = 'Price'
    p.xaxis.axis_label = 'Date'

    p.select_one(HoverTool).tooltips = [
    ('Date', '@DATE'),(legend1, '@VALUE1'),(legend2, '@VALUE2')
    ]

    return p




