# ------------------------------------------------------
# FILE PURPOSE: Connect backend linear regression implementation to frontend
# ------------------------------------------------------


# ------------------------------------------------------
# Imports
# ------------------------------------------------------
# Imports of libraries
from flask import Flask, render_template, request
app = Flask(__name__)

# Import of backend file, WHR.py
from WHR import predict_happiness, max_scores, Y, country_names, latitudes, longitudes


# ------------------------------------------------------
# Method to initialise and retrieve values on frontend
# ------------------------------------------------------
@app.route('/', methods = ['GET'])
def index():
    # print('HappiView')
    return render_template('webUI.html', score_string=" ",
                           mincountry1_details=None,
                           mincountry1_lat=0,
                           mincountry1_lon=0,
                           gdp_webInput = 0, ss_webInput = 0, 
                           health_webInput = 0, 
                           freedom_webInput = 0, generos_webInput = 0, 
                           corrup_webInput = 0, gdp_max = max_scores[0], socsupp_max = max_scores[1],
                           healthylifeexpec_max = max_scores[2],
                           freedom_max = max_scores[3], 
                           generos_max = max_scores[4],
                           corrup_max = max_scores[5])


# ------------------------------------------------------
# Method to output data to frontend using a POST request
# ------------------------------------------------------
@app.route('/submit', methods = ['POST'])

def submit():

    # Obtain slider values
    gdp_webInput = float(request.form.get('gdp_webInput'))
    ss_webInput = float(request.form.get('ss_webInput'))
    health_webInput = float(request.form.get('health_webInput'))
    freedom_webInput = float(request.form.get('freedom_webInput'))
    generos_webInput = float(request.form.get('generos_webInput'))
    corrup_webInput = float(request.form.get('corrup_webInput'))

    # Apply WHR.py's multiple linear regression formula to calculate the user-generated happiness score
    score = (predict_happiness(gdp_webInput, ss_webInput, health_webInput, freedom_webInput, generos_webInput, corrup_webInput))
    score = score[0]

    # Convert the user-generated happiness score into a string for safe submission to the frontend
    score_string = f'{score:.3f}'


    # ------------------------------------------------------
    # Search for a country with a similar happiness score to the user-generated happiness score
    # ------------------------------------------------------

    # Create an array to store the differences between country's happiness scores and the user-generated score
    diffs_score_CountryScores = []
    for country_score in Y:
        diffs_score_CountryScores.append(abs(country_score - score))

    # Find the minimum difference in the array of differences (diffs_score_CountryScores)
    min_diffs_scores = min(diffs_score_CountryScores)

    # Trace back to this similar country's index in the array of differences
    mincountry1_index = diffs_score_CountryScores.index(min_diffs_scores)

    # Use this index to find its score and name
    mincountry1_score = Y.iloc[mincountry1_index]
    mincountry1_name = country_names[mincountry1_index]

    # Add the details (name and score) of the similar country to an array
    mincountry1_details = [mincountry1_name, mincountry1_score]

    # Use the similar country's index position in the array of differences to fetch its latitude and longitude
    mincountry1_lat = (latitudes[mincountry1_index])
    mincountry1_lon = (longitudes[mincountry1_index])

    # Update the similar country's details with its latitude and longitude for plotting a marker on the map
    mincountry1_details = [mincountry1_name, mincountry1_score, mincountry1_lat, mincountry1_lon]
    
    # Submit the processed information to the frontend
    return render_template('webUI.html', score_string=score_string,
                           mincountry1_details=mincountry1_details,
                           mincountry1_lat=mincountry1_lat,
                           mincountry1_lon=mincountry1_lon, 
                           gdp_webInput=gdp_webInput, 
                           ss_webInput = ss_webInput, 
                           health_webInput = health_webInput, 
                           freedom_webInput = freedom_webInput, 
                           generos_webInput = generos_webInput, 
                           corrup_webInput = corrup_webInput, 
                           gdp_max = max_scores[0], socsupp_max = max_scores[1],
                           healthylifeexpec_max = max_scores[2],
                           freedom_max = max_scores[3], 
                           generos_max = max_scores[4],
                           corrup_max = max_scores[5])


# ------------------------------------------------------
# Ensure that processing of the slider inputs, outputting of the score and plotting of the marker occurs if this file is run only
# ------------------------------------------------------
if __name__ == '__main__':
    
    # Initiate the Flask server and enable external access to the website
    app.run(debug = True, host = '0.0.0.0')