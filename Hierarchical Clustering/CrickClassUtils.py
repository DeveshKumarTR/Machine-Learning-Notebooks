""" This file has the utilities that we will be using for our Classifcation activities.
Here we have the function for extracting the X and y value from the Dataframe
We also have the function to visualize the results of the Classifier """

import pandas as pd 
import numpy as np 


#####################################################
""" The function to extract X and y values
Please note that this function extracts column 1 till the last column for X
It is assumed that the first column -- column 0 -- is of no interest. 
And the last column will be extracted into 'y'

It is assumed that the X values have no categorical values
It is also assumed that the y values are categorical in nature. 

The function performs scaling of the X values
The function also performs LabelEncoding of the y values

The function returns: X,Y, Scaler and Encoder """
########################################################

### Let us write function that pre-processes the data 
def getXyScalerEncoder(workingdf,scalingdf):
     
    #Let us split the data into input and output
    #We are using all the columns except the first and the last
    #X = workingdf.iloc[:, [3,16]].values
    X = workingdf.iloc[:, 1:-1].values
    #And the last column as the output
    y = workingdf.iloc[:,-1].values 
    
    ## Let us also get the xRef and yRef from the scalingdf
    ## These are needed for scaling and encoding
    #XRef = scalingdf.iloc[:, [3,16]].values
    XRef = scalingdf.iloc[:, 1:-1].values
    yRef = scalingdf.iloc[:,-1].values 
    
    ## The y values are categorical, so, let's encode them
    ## Using LabelEncoder
    from sklearn.preprocessing import LabelEncoder
    labEnc = LabelEncoder()
    labEnc.fit(yRef)
    y = labEnc.transform(y)
   
    #We of course will have to do feature scaling as well
    from sklearn.preprocessing import StandardScaler
    stdSc = StandardScaler()
    stdSc.fit(XRef)
    X = stdSc.transform(X)
    
    return X,y,stdSc,labEnc


###########################################################
""" The function below visualizes the Confusion Matrix and the Accuaracy Score
The inouts for the function are: Confusion Matrix and Accuracy Score. 
And it returns nothing  """
###########################################


def visualizeConfusionMatrix(actual_values, predicted_values):

	y_test = actual_values
	y_pred = predicted_values

	from sklearn.metrics import accuracy_score
	score = accuracy_score(y_test, y_pred)

	from sklearn import metrics
	cm = metrics.confusion_matrix(y_test, y_pred)

	import matplotlib.pyplot as plt
	import seaborn as sns
	
	plt.figure(figsize=(9,9))
	sns.heatmap(cm, annot=True, fmt=".3f", linewidths=.5, square = True, cmap = 'Blues_r');
	plt.ylabel('Actual label');
	plt.xlabel('Predicted label');

	all_sample_title = 'Accuracy Score: {0}'.format(score)
	plt.title(all_sample_title, size = 15);


############################################################
""" The following function visualizes the Classifier performance 
as a contour chart with the predicted values shown as dots

Input: X values, y values, Classifier object, Scaler object, Encoder object
       Optionally - Title for the chart and labels for horizontal and vertical axes

Output: Returns the plot object """
####################################################

def visualizeClassifierPlot(X_vals, y_vals, classifier, scaler, encoder, title="No Title",X_label="X Values", y_label="Y Values"):
    import matplotlib.pyplot as plt
    import numpy as np
    #Now, let us visualize the results.
    #This is bit more involved than other visualizations we have done so far.
    X_set, y_set = X_vals, y_vals
    #X_set = scaler.inverse_transform(X_set)
    #X_set = X_vals[:,[3,16]]
    clfr = classifier
    
    #We will need to color an entire area based on the choice.
    #To do this, we will get all the possible points in that area
    #So, we will create mesh-grids with all points from one less than min and 1 more than max points
    X1, X2 = np.meshgrid(np.arange(start = X_set[:,0].min()-1, stop=X_set[:,0].max()+1, step=0.01),
                         np.arange(start = X_set[:,1].min()-1, stop=X_set[:,1].max()+1, step=0.01))



    #We need a color mapper to map our two classes
    #We will use ListedColormap
    from matplotlib.colors import ListedColormap
    plt.title(title)
    plt.xlabel(X_label)
    plt.ylabel(y_label)
    
    #plt.xlabel(X_label="Runs Scored")
    #plt.ylabel(y_label="Wickets Taken")

    #We will use the contour function to draw the regions
    #plt.contourf(X1,X2,clfr.predict(X_vals).T.reshape(X1.shape),
                #alpha=0.4, cmap = ListedColormap(("magenta","blue")))
    plt.contourf(X1,X2,clfr.predict(np.array([X1.ravel(),X2.ravel()]).T).reshape(X1.shape),
                alpha=0.4, cmap = ListedColormap(("magenta","blue")))

    #Let us limit our plot areas to actual min & max
    plt.xlim(X1.min(), X1.max())
    plt.ylim(X2.min(), X2.max())

    #Now let us create a scatter plot using our training dataset
    
    for i, j in enumerate(np.unique(y_set)):
        plt.scatter(X_set[y_set == j, 0],X_set[y_set == j,1],
                   c = ListedColormap(("magenta","blue"))(i),label=encoder.inverse_transform(np.array(j).reshape(1,-1)))
    

    #Let us put up a legend
    plt.legend()

    return plt