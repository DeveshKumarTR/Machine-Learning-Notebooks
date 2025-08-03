import pandas as pd
#import geopandas as gp 

#### Function to actually build the map
def build_map(map_dataframe, map_title):
    
    #### We need the basic figure from bokeh
    from bokeh.plotting import figure
    
     # Import Tools from bokeh.models
    from bokeh.models import HoverTool, BoxZoomTool, CrosshairTool, ResetTool, SaveTool, PanTool
    
    hover = HoverTool(tooltips=[
    ("(Long, Lat)", "($x, $y)"),
    ("Country", "@COUNTRY"),
    ("Developed","@DEVELOPED")
    ])
    hover.point_policy = "follow_mouse"
    tools = [BoxZoomTool(), SaveTool(), ResetTool(), PanTool(), hover]    
    
    #### Bokeh provides GeoJSONDataSource for mapping the data easily
    from bokeh.models import GeoJSONDataSource
    
    #### Bokeh provides a color mapper to map categories into color
    from bokeh.models import CategoricalColorMapper
    
    #### The content of the DataFrame needs to be converted to a GeoJSON for mapping
    mapJSON = map_dataframe.to_json()
        
    #### Let us convert our JSON to GeoJSONDataSource
    mapSource = GeoJSONDataSource(geojson=mapJSON)
    
    #### Let us use the CategoricalColorMapper to map the countries based on our classification
    #print(map_dataframe.info())
    classes = map_dataframe.DEVELOPED.unique()

    ### Color palette to he used for mapping
    from bokeh.palettes import Spectral

    my_palette = Spectral[len(classes)]
    colorMapper = CategoricalColorMapper(factors=classes, palette=my_palette)
    
    mapPlot = figure(title=map_title, \
                     plot_width=1000,plot_height=600,tools=tools)
    
    #bokeh automatically converts the coordinates to nested lists for us to draw multi patches(counties)
    mapPlot.patches('xs', 'ys', source=mapSource,
          color=dict(transform=colorMapper,field='DEVELOPED'),
          hover_fill_color=dict(transform=colorMapper,field='DEVELOPED'),
          line_color="white", 
          line_width=1.5,
          hover_line_color="orange")
    
    #### This is needed only because of the problem with legend in GeoJSONDataSource and Bokeh
    for factor, color in zip(colorMapper.factors, colorMapper.palette):
        mapPlot.circle(x=[], y=[], fill_color=color, legend=factor)
        
    #### Let us set the location of the legend
    mapPlot.legend.location = "bottom_left"
     
    return mapPlot, mapSource
    
    

#### Function to actually build the map
def build_cluster_map(map_dataframe, map_title):
    
    #### We need the basic figure from bokeh
    from bokeh.plotting import figure
    
     # Import Tools from bokeh.models
    from bokeh.models import HoverTool, BoxZoomTool, CrosshairTool, ResetTool, SaveTool, PanTool
    
    hover = HoverTool(tooltips=[
    ("(Long, Lat)", "($x, $y)"),
    ("Country", "@COUNTRY"),
    ("Cluster","@CLUSTER")
    ])
    hover.point_policy = "follow_mouse"
    tools = [BoxZoomTool(), SaveTool(), ResetTool(), PanTool(), hover]    
    
    #### Bokeh provides GeoJSONDataSource for mapping the data easily
    from bokeh.models import GeoJSONDataSource
    
    #### Bokeh provides a color mapper to map categories into color
    from bokeh.models import CategoricalColorMapper
    
    #### The content of the DataFrame needs to be converted to a GeoJSON for mapping
    mapJSON = map_dataframe.to_json()
        
    #### Let us convert our JSON to GeoJSONDataSource
    mapSource = GeoJSONDataSource(geojson=mapJSON)
    
    #### Let us use the CategoricalColorMapper to map the countries based on our classification
    #print(map_dataframe.info())
    classes = map_dataframe.CLUSTER.unique()
    print(classes)

    ### Color palette to he used for mapping
    from bokeh.palettes import Spectral

    my_palette = Spectral[len(classes)]
    colorMapper = CategoricalColorMapper(factors=classes, palette=my_palette)
    
    mapPlot = figure(title=map_title, \
                     plot_width=1000,plot_height=600,tools=tools)
    
    #bokeh automatically converts the coordinates to nested lists for us to draw multi patches(counties)
    mapPlot.patches('xs', 'ys', source=mapSource,
          color=dict(transform=colorMapper,field='CLUSTER'),
          hover_fill_color=dict(transform=colorMapper,field='CLUSTER'),
          line_color="white", 
          line_width=1.5,
          hover_line_color="orange")
    
    #### This is needed only because of the problem with legend in GeoJSONDataSource and Bokeh
    for factor, color in zip(colorMapper.factors, colorMapper.palette):
        mapPlot.circle(x=[], y=[], fill_color=color, legend=factor)
        
    #### Let us set the location of the legend
    mapPlot.legend.location = "bottom_left"
     
    return mapPlot, mapSource
    

#### Function to actually show the map in a HTML file
def show_cluster_map(cluster_df, title = "Cluster Map"):
    fullDF = cluster_df
    map_title = title
    
    #### Now let us put this into a map!
    #### The outline map is in a dataframe
    #### Let us read that
    mapDF = pd.read_pickle("world-med-res-map.pkl")
    
    #### We need to add the DEVELOPED column to this dataframe
    #### We will first add a new column by that name
    #### And initialize it to "DATA NOT AVAILABLE"
    mapDF["CLUSTER"] = "DATA NOT AVAILABLE"
    
    #print(mapDF.info())

    #### Now let us update this column using the values from
    for i in range(0,len(fullDF)):
        country = fullDF.iloc[i]['COUNTRY']
        cluster = fullDF.iloc[i]['CLUSTER']

        mapDF.loc[mapDF['COUNTRY']==country, 'CLUSTER'] = cluster
          
    mapPlot, mapSource = build_cluster_map(mapDF,map_title)
    
    #### We will output the map to an HTML file
    from bokeh.io import output_notebook,output_file,show
    output_file("cluster_map.html")
       
    #### Finally display the map
    show(mapPlot)


#### Function to actually show the map in a HTML file
def show_in_the_map(labeldf, targetdf, classifier_name, title ):
    fullDF = pd.concat([labeldf,targetdf])
    map_title = title
    
    #### Now let us put this into a map!
    #### The outline map is in a dataframe
    #### Let us read that
    mapDF = pd.read_pickle("world-med-res-map.pkl")
    
    #### We need to add the DEVELOPED column to this dataframe
    #### We will first add a new column by that name
    #### And initialize it to "DATA NOT AVAILABLE"
    mapDF["DEVELOPED"] = "DATA NOT AVAILABLE"
    
    #print(mapDF.info())

    #### Now let us update this column using the values from
    for i in range(0,len(fullDF)):
        country = fullDF.iloc[i]['COUNTRY']
        developed = fullDF.iloc[i]['DEVELOPED']

        mapDF.loc[mapDF['COUNTRY']==country, 'DEVELOPED'] = developed

    print("Map Title: ", map_title)  
    mapPlot, mapSource = build_map(mapDF,map_title)
    
    #### We will output the map to an HTML file
    from bokeh.io import output_notebook,output_file,show
    print("HTML File: ", classifier_name+"_map.html")
    output_file(classifier_name+"_map.html")
       
    #### Finally display the map
    show(mapPlot)
    
    
    
    
    