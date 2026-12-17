
COM6103 Data Science Assessment
Student Number: 2304631
Project: South Yorkshire vs West Yorkshire Crime Statistics


Project Overview 

This assignment tasked me with designing an interactive dashboard, combining a data set of my choice to answer questions I chose. For the assignment i decided to compare
South and West Yorkshire police data to answer three questions - 
1. How do recorded crime volumes compare between South Yorkshire and West Yorkshire?
2. How do the different types of recorded crime compare between the two areas?
3. Which neighbourhoods have the highest numbers of recorded incidents?

I got the data from the police data website https://data.police.uk/about/
The data sets include information on crime types, approx locations of the crimes, neighbourhoods and investigative outcomes. 

I developed the dashboard with the following technologies 

- Streamlit: Creates the interactive dashboard.
- Pandas: Loads, combines and analyses the datasets.
- Plotly: Creates interactive graphs.
- NumPy: Performs mathematical calculations.
- SciPy: Performs statistical testing.

The dashboard has the following sections - 
Overview
Compares the total number of recorded incidents between South Yorkshire and West Yorkshire.

Crime Categories
Compares different types of crime using bar charts, percentages and percentage-point differences.

Crime Map
Displays approximate crime locations and identifies neighbourhood areas with higher recorded incident counts.

Statistical Analysis
Uses a chi-square test to investigate whether crime categories are associated with police force area.
Cramér's V is also used to measure the strength of this relationship.

Data Explorer
Checks the datasets for missing values, invalid geographical coordinates and potential duplicate records.

Ethics & Limitations
Explains the legal, ethical, equality and diversity considerations associated with analysing crime statistics.

Key Findings
Summarises the main findings and answers the three research questions.

Sensitivity Analysis
Compares the statistical results with and without anti-social behaviour to investigate whether this affects the findings.

Data Preparation
Before analysing the datasets, I completed the following steps:
1. Loaded both CSV files using Pandas.
2. Checked that the required columns were available.
3. Added a label identifying the police force for each record.
4. Combined the datasets into one DataFrame.
5. Checked for missing values and potential duplicate records.
6. Converted geographical coordinates into numerical values for mapping.
7. Used interactive filters to explore different crime categories.
Records with invalid coordinates were excluded from the map but retained in the overall analysis.
Potential duplicate records were identified but not automatically deleted because separate incidents may share identical published information.


How to Run the Dashboard
Step 1: Install Python
Step 2: Install the required libraries
Open a terminal and enter:
python -m pip install streamlit pandas plotly numpy scipy
Step 3: Download the project files
Ensure the following files are saved in the same folder:
- yorkshire_crime_dashboard.py
- 2026-10-south-yorkshire-street.csv
- 2026-10-west-yorkshire-street.csv
Step 4: Run the dashboard
Open the project folder in Visual Studio Code.
Enter the following command in the terminal:
python -m streamlit run yorkshire_crime_dashboard.py
The dashboard should open automatically in a web browser.
The default address is:
http://localhost:8501

statistical Methods
Several techniques were used to analyse the data.
Descriptive Statistics
Recorded incident counts and percentages were calculated to compare the two police force areas.
Chi-Square Test
A chi-square test was used to investigate whether crime category and police force area were associated.
Cramér's V
Cramér's V was calculated to measure the strength of the statistical relationship.
Sensitivity Analysis
The analysis was repeated without anti-social behaviour to examine whether including this category affected the statistical results.
These techniques helped investigate the differences between the datasets beyond simply comparing total incidents.


Research Limitations
The investigation has several limitations:

- The datasets cover October 2026 only.
- Not every crime is reported to the police.
- Police recording practices may differ between areas.
- The comparison does not account for population differences.
- Published crime locations are approximate rather than exact addresses.
- Statistical relationships do not establish what causes crime.
These limitations are important when interpreting the findings.


Legal and Ethical Considerations
The investigation uses publicly available Police.uk datasets.
The data is published under the Open Government Licence v3.0.
Privacy was considered by using the published approximate crime locations without attempting to identify individuals.
Equality and diversity were also considered because recorded crime statistics should not be used to make unfair assumptions about communities or demographic groups.
The dashboard includes explanations of these limitations to encourage responsible interpretation.

Conclusion
This project demonstrates how Python can be used to analyse publicly available crime statistics and present the findings through an interactive dashboard.
The investigation identified differences in recorded crime volumes, crime categories and geographical distributions between South Yorkshire and West Yorkshire.
West Yorkshire recorded more incidents during October 2026, although this does not necessarily mean it has a higher crime rate.
Future improvements could include analysing additional months of data and using population figures to calculate crime rates per 100,000 residents.




