# ------------------------------------------------------
# FILE PURPOSE: Process the World Happiness Report's (WHR) 2024 Database to implement the multiple linear regression formula
# ------------------------------------------------------


# ------------------------------------------------------
# Imports
# ------------------------------------------------------
import pandas as pd                     # For interaction with the WHR's Excel database
import numpy as np                      # For cleaning the WHR database
from sklearn import linear_model        # For the multiple linear regression formula used to train the happiness score predictor subprogram
from geopy.geocoders import Nominatim   # For the fetching of the countries' respective latitudes and longitudes


# Declare the file path to the WHR database
path = '/Users/akshithareddy/Library/CloudStorage/OneDrive-Personal/Documents/WHR25_Data_Figure_2.1.xlsx'


# ------------------------------------------------------
# Access the WHR database
# ------------------------------------------------------
WHR2024 = pd.read_excel(path)

# Test extraction of columns from the database using the GDP column
gdp_column = WHR2024['Explained by: Log GDP per capita']
y_values_GDP = gdp_column.tolist()
# print('GDP =', y_values_GDP)

# Extract country names for frontend output
country_column = WHR2024['Country name']
country_names = country_column.tolist() 


# ------------------------------------------------------
# Clean the WHR database, as the WHR database has missing or blank values
# ------------------------------------------------------

# Enable complete output of the WHR database's dataframes for any test prints to see if access to the spreadsheet is correct
# pd.set_option('display.max_rows', None)
# pd.set_option('display.max_columns', None)

# Declare columns needing cleaning for (multiple) linear regression implementation to correctly work, as it only takes in numerical values.
toclean_cols = [
    'Ladder score',
    'Explained by: Log GDP per capita',
    'Explained by: Social support',
    'Explained by: Healthy life expectancy',
    'Explained by: Freedom to make life choices',
    'Explained by: Generosity',
    'Explained by: Perceptions of corruption'
]


# Replace empty cells in the WHR database with the recognised non-numerical or missing-value data type, NaN.
WHR2024[toclean_cols] = WHR2024[toclean_cols].replace(['', ' ', '  ', '   '], np.nan)

# Since the linear regression library being used, sci-kit or sklearn, only processes numerical values, convert the columns needed for the regression to
# a strictly numeric type and assing NaN to values unable to be converted
WHR2024[toclean_cols] = WHR2024[toclean_cols].apply(pd.to_numeric, errors='coerce')


# ------------------------------------------------------
# Implement the multiple linear regression
# ------------------------------------------------------

# Complete the Cleaned Columns sheet by appending the latitudes and longitudes for each country
# As this is reverse geocoding, Nominatim is required

def fetch_lat_long(location):
    # Name this program WHR_Lat_and_Long and allow 10 seconds for a response from the Nominatim server
    geolocator = Nominatim(user_agent='WHR_Lat_and_Long', timeout=10)
    location = geolocator.geocode(location)                       # Reverse geocode the parameter (location) to fetch its latitude and longitude using the Nominatim API

    # If the reverse geocoding is successful, turn location into a recognised location object, otherwise it becomes a None value
    if location:
        latitude = location.latitude
        longitude = location.longitude
        return latitude, longitude
    else:
        return None

# Only create and fill in arrays for latitude and longitude if the file is run directly 
if __name__ == '__main__':

    # Initialise arrays for the latitudes and longitudes
    latit_column = []
    longit_column = []

    # Find the latitude and longitudee of each country in the WHR Excel sheet's Country name column
    for country in WHR2024['Country name']:
        loc_details = fetch_lat_long(country)
        # Test print to see if the subprogram is able to output anything
        # print(loc_details)

        # If the latitude and longitude details are None, meaning that they cannot be found for that country, 
        # the country must be Taiwan in geopy's library, so fetch Taiwan's latitude and longitude instead
        if loc_details == None:
            loc_details = fetch_lat_long('Taiwan')
            # Output Taiwan's latitude and longitude to verify using Google if correct information has been fetched 
            # print(loc_details)

        # Append the fetched latitude and longitude to their respective columns
        if loc_details: # To prevent a TypeError that will occur if loc_details is None instead
            
            # Append the fetched latitude to the latit_column array
            latit_column.append(loc_details[0])
            
            # Append the fetchec longitude to the longit_column array
            longit_column.append(loc_details[1])

# Test print to see if fetching of latitude and longitude using the above for loop
# is working as expected    
# print(latit_column)
# print(longit_column)


    # Clean the latit_column and longit_column in the same way the WHR's uncleaned columns
    # were cleaned and create new columns for them in WHR2024 (the WHR Excel database)

    # Clean and append to WHR2024 the latit_column using pandas' Series 
    WHR2024['Latitude'] = pd.Series(latit_column).apply(pd.to_numeric, errors='coerce')
    
    # Clean and append to WHR2024 the longit_column using pandas' Series
    WHR2024['Longitude'] = pd.Series(longit_column).apply(pd.to_numeric, errors='coerce')

    # Create a dataframe with all cleaned columns
    df_cleaned = WHR2024[['Country name'] + toclean_cols + ['Latitude'] + ['Longitude']]

    # Create a new sheet named Cleaned Columns and append df_cleaned, the dataframe containing all cleaned columns
    with pd.ExcelWriter(path, engine = 'openpyxl', mode = 'a', if_sheet_exists = 'overlay') as writer:
        df_cleaned.to_excel(writer, sheet_name = 'Cleaned Columns')


# Convert the columns in Cleaned Columns into arrays for substitution into the linear regression method

# Access the Cleaned Columns sheet now instead of the uncleaned, 2024 sheet in WHR's database
WHR2024 = pd.read_excel(path, sheet_name = 'Cleaned Columns')

# Test print to see if accessing the correct sheet
# Row 52 (the country being Oman) has a missing value in the Perc of Corr column,
# the output for row 51 should be 0.0..., otherwise the uncleaned (incorrect) sheet is
# being accessed
# print(WHR2024['Explained by: Perceptions of corruption'])


# Create an array containing the Latitude and Longitude columns from the Cleaned Columns sheet
# Create an array containing Cleaned Columns' Latitude column
latitudes = WHR2024['Latitude']
latitudes = latitudes.tolist()
# Test print to see if accessing the correct column
# print(latitudes)

# Create an array containing Cleaned Columns' Longitude column
longitudes = WHR2024['Longitude']
longitudes = longitudes.tolist()
# Test print to see if accessing the correct column
# print(longitudes)

# Assign WHR2024 as the dataframe to be used for implementing the multiple linear regression formula
df_multlinreg = WHR2024

# Assign the explanatory factors, now cleaned and in the Cleaned Columns sheet, and now in the df_multlinreg dataframe
# to X, also known as the feature variables
X = df_multlinreg[['Explained by: Log GDP per capita', 'Explained by: Social support', 'Explained by: Healthy life expectancy', 'Explained by: Freedom to make life choices', 'Explained by: Generosity', 'Explained by: Perceptions of corruption']]

# Assign the happiness score to Y, also known as the dependent variable, as this happiness score is going
# to be predicted
Y = df_multlinreg['Ladder score']

# Create the multiple linear regression model using sklearn's linear_model library
regr = linear_model.LinearRegression()

# Train the model using the input dataframes
regr.fit(X, Y)

# Create a subprogram calculating the happiness score
def predict_happiness(GDP, SocSupp, HealthyExpec, Freedom, Generosity, Corruption):
    score = (regr.predict([[GDP, SocSupp, HealthyExpec, Freedom, Generosity, Corruption]]))
    return score

# Test output to check if the predict_happiness subprogram works as expected
# predict_happiness(2, 0, 0, 0, 0, 0)


# ------------------------------------------------------
# Calculate the maximum values for each explanatory factor to use as the maximum value for the frontend's sliders
# ------------------------------------------------------
# Initialise an array, max_scores, to store each explanatory factors highest score
max_scores = []

# Access the WHR database for reading the explanatory factors only
WHR2024 = pd.read_excel(path, sheet_name='Cleaned Columns', usecols='C:H')

# Append each explanatory factor column's maximum value to the max_scores array
for column in WHR2024:
    max_score = (np.max(WHR2024[column]))       # uses np.max as it will find the highest absolute value
    max_scores.append(float(max_score))

# Test print to see if max_scores are the highest for each column and the output is in an array
# print(max_scores)