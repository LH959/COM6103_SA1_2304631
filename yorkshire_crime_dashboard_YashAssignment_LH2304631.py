
# COM6103 - DATA SCIENCE ASSESSMENT
# YORKSHIRE CRIME INTELLIGENCE DASHBOARD
# South Yorkshire vs West Yorkshire


import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

from scipy.stats import chi2_contingency
from pathlib import Path


st.set_page_config(
    page_title="Yorkshire Crime Dashboard",
    layout="wide"
) # Dashboard config 

# Dashboard styling
st.markdown("""
<style>

.stApp {
    background-color: #0b1425;
    color: #e9f0fb;
}

[data-testid="stSidebar"] {
    background-color: #121f35;
}

[data-testid="stMetric"] {
    background-color: #182942;
    border: 1px solid #304563;
    border-radius: 14px;
    padding: 18px;
}

h1, h2, h3 {
    color: #f4f8ff !important;
}

</style>
""", unsafe_allow_html=True)



st.title("Yorkshire Crime Dashboard")

st.write(
    "COM6103 Data Science Assessment | "
    "South Yorkshire vs West Yorkshire crime statistics"
)

st.divider()

st.sidebar.header("Crime Data")

south_file = st.sidebar.file_uploader(
    "Upload South Yorkshire Crime Data",
    type=["csv"]
)

west_file = st.sidebar.file_uploader(
    "Upload West Yorkshire Crime Data",
    type=["csv"]
)

folder = Path(__file__).resolve().parent

south_path = folder / "2026-10-south-yorkshire-street.csv" # Paths for the datasets saved in case the user does not upload their own files
west_path = folder / "2026-10-west-yorkshire-street.csv"

@st.cache_data
def load_data(source):
    return pd.read_csv(source, low_memory=False) # here panda reads the csv files and loads them into a dataframe for analysis


if south_file is not None:
    south = load_data(south_file)

elif south_path.exists():
    south = load_data(south_path)

else:
    st.warning("No data loaded")
    st.stop()


if west_file is not None:
    west = load_data(west_file)

elif west_path.exists():
    west = load_data(west_path)

else:
    st.warning("No data loaded.")
    st.stop()

required_columns = [
    "Month",
    "Crime type",
    "LSOA name",
    "Latitude",
    "Longitude",
    "Last outcome category" #validation for the columns 
]

for name, dataset in [
    ("South Yorkshire", south),
    ("West Yorkshire", west)
]:
    missing = [
        col for col in required_columns
        if col not in dataset.columns
    ]

    if missing:
        st.error(f"{name} is missing: {missing}")
        st.stop()


south["Police Force"] = "South Yorkshire"
west["Police Force"] = "West Yorkshire" # I added a label to show which police force each record belongs to.
# This is important because both datasets will be combined.

# Combine both datasets
df = pd.concat(
    [south, west],
    ignore_index=True
)

st.sidebar.header("Filters")

crime_types = sorted(
    df["Crime type"].dropna().unique() # this allows the user to select which crime types they want to analyse from the sidebar
)

selected_crimes = st.sidebar.multiselect(
    "Select Crime Categories",
    crime_types,
    default=crime_types
)

months = sorted(
    df["Month"].dropna().unique()
)

selected_months = st.sidebar.multiselect( # this does the same but for the months although i have only used october for this assignment
    "Select Months",
    months,
    default=months
)

if not selected_crimes or not selected_months:
    st.warning("Select at least one crime type and month.")
    st.stop()

filtered_df = df[
    df["Crime type"].isin(selected_crimes)
    & df["Month"].isin(selected_months)
].copy()

south_count = len(
    filtered_df[
        filtered_df["Police Force"] == "South Yorkshire"
    ]
)

west_count = len(
    filtered_df[
        filtered_df["Police Force"] == "West Yorkshire"
    ]
)

total_crimes = len(filtered_df)

difference = west_count - south_count


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "South Yorkshire",
        f"{south_count:,}"
    )

with col2:
    st.metric(
        "West Yorkshire",
        f"{west_count:,}"
    )

with col3:
    st.metric(
        "Total Recorded Incidents",
        f"{total_crimes:,}"
    )

with col4:
    st.metric(
        "West Minus South",
        f"{difference:+,}"
    )


st.caption(
    "These figures represent recorded incidents, "
    "not population-adjusted crime rates."
)

st.divider()

tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "Overview",
    "Crime Categories",
    "Crime Map",
    "Statistical Analysis",
    "Data Explorer",
    "Ethics & Limitations",
    "Key Findings",
    "Sensitivity Analysis"
]) # all the tabs for my dashboard


# Crime overfiew tab 1
with tab1:

    st.header("Crime Comparison")

    st.subheader("Research Question 1")

    st.write(
        "How do recorded crime volumes compare "
        "between South and West Yorkshire?"
    )

    comparison = pd.DataFrame({

        "Police Force": [
            "South Yorkshire",
            "West Yorkshire"
        ],

        "Recorded Incidents": [
            south_count,
            west_count
        ]

    })

    fig = px.bar(

        comparison,

        x="Police Force",
        y="Recorded Incidents",

        color="Police Force",

        text="Recorded Incidents",

        title="Recorded Crime Comparison",

        color_discrete_map={
            "South Yorkshire": "#13a89e",
            "West Yorkshire": "#5267d8"
        }

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Why This Visualisation Was Chosen")

    st.write(
        " I have chosen to use a bar char because it provides "
        "a clearer comparison of the recorded crime volumes "
        "between South Yorkshire and West Yorkshire. "
        "Bar charts are appropriate for comparing "
        "numerical counts across different categories."
        "And the easiest way to understand the volume of different crimes "
    )

    st.write(
        "However, i have not accounted "
        "for the differences in population size. "
        "Therefore, higher recorded crime totals "
        "does not necessarily mean that there is a higher "
        "individual risk of experiencing crime."
    )

    if south_count > 0:

        percentage_difference = (
            (west_count - south_count)
            / south_count
        ) * 100

        st.write(
            f"West Yorkshire has "
            f"{percentage_difference:.1f}% "
            f"more recorded incidents than South Yorkshire."
        )

    else:
        st.info(
            "A percentage difference cannot be calculated "
            "because South Yorkshire has zero selected records."
        ) # validation for if there are no records in south yorkshire in case of file failure etc

    st.info(
        "Raw crime totals do not account for population "
        "differences between the two regions."
    )

# Crime category comparison tab 2


with tab2:

    st.header("Crime Category Comparison")

    st.subheader("Research Question 2")

    st.write(
        "How does the distribution of crime categories "
        "differ between the two police forces?"
    )

    category_counts = (

        filtered_df.groupby(
            ["Crime type", "Police Force"]
        )

        .size()

        .reset_index(name="Count")

    )

    fig = px.bar(

        category_counts,

        x="Crime type",
        y="Count",

        color="Police Force",

        barmode="group",

        title="Crime Categories by Police Force"

    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Choice of Visualisation")

    st.write(
        "I used grouped bar charts to compare "
        "the recorded crime categories between the two "
        "police force areas in Yorkshire."
    )

    st.write(
        "The first chart compares the number of "
        "recorded incidents in each category, "
        "while the second compares the percentages."
    )

    st.write(
        "Percentage comparisons are particularly useful "
        "because South Yorkshire and West Yorkshire "
        "have different total numbers of recorded incidents."
    )

    st.write(
        "However, percentages represent the distribution "
        "of recorded incidents rather than population based "
        "crime rates."
    )

    st.subheader("Crime Category Percentages")

    totals = {
        "South Yorkshire": south_count,
        "West Yorkshire": west_count
    }

    category_counts["Percentage"] = (
        category_counts.apply( # percentage calculation for the crime categories
            lambda row:
            100 * row["Count"] / totals[row["Police Force"]]
            if totals[row["Police Force"]] > 0
            else 0,
            axis=1
        )
    )

    fig2 = px.bar(

        category_counts,

        x="Crime type",
        y="Percentage",

        color="Police Force",

        barmode="group",

        title="Crime Category Distribution (%)"

    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

    st.subheader("Crime Category Percentage-Point Differences")

    st.write(
        "This analysis compares the percentage of "
        "recorded incidents belonging to each crime "
        "category in South and West Yorkshire."
    )

    category_comparison = pd.crosstab(
        filtered_df["Crime type"],
        filtered_df["Police Force"]
    )

    
    category_comparison = category_comparison.reindex( # this is to make sure both south and west are represented in comparison
        columns=["South Yorkshire", "West Yorkshire"],
        fill_value=0
    )

    totals = category_comparison.sum(axis=0) # this calculates the total number of crimes for each police force

    if (totals > 0).all():

        category_percentages = (
            category_comparison
            .div(totals, axis=1)
            * 100
        )

        category_percentages["Difference"] = (
            category_percentages["South Yorkshire"]
            - category_percentages["West Yorkshire"]
        )

        results = category_percentages.reset_index()

        results = results.sort_values(
            "Difference",
            ascending=True
        )

        # Create interactive chart
        fig = px.bar(
            results,
            x="Difference",
            y="Crime type",
            orientation="h",
            color="Difference",
            color_continuous_scale="RdBu",
            color_continuous_midpoint=0,
            title="Crime Category Percentage-Point Differences",
            labels={
                "Difference": "South minus West (percentage points)"
            }
        )

        fig.add_vline(
            x=0,
            line_color="white",
            line_width=2
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Interpretation")

        largest_difference = results.loc[
            results["Difference"].abs().idxmax()
        ]

        category = largest_difference["Crime type"]
        difference = largest_difference["Difference"]

        if difference > 0:
            region = "South Yorkshire"
        elif difference < 0:
            region = "West Yorkshire"
        else:
            region = "neither region"

        st.write(
            f"The largest percentage-point difference "
            f"was found in **{category}**. "
            f"This category represented a "
            f"{abs(difference):.2f} percentage-point "
            f"larger share in **{region}**."
        )

        st.subheader("Why This Method Was Chosen")

        st.write(
            "I used percentage point differences"
            "to compare the distribution of "
            "crime categories between the two regions."
        )

        st.write(
            "This method accounts for differences in "
            "the total number of recorded incidents "
            "in each of the datasets, making category "
            "comparisons more meaningful and relevant."
        )

        st.warning(
            "These percentages describe the composition "
            "of recorded incidents. They are not "
            "adjusted based on population size or crime rates."
        )

    else:

        st.warning(
            "Both police forces need at least one "
            "record for this comparison."
        ) # this is in case of failure in validation for datasets

# Geographical crime analysis tab 3

with tab3:

    st.header("Geographical Crime Analysis")

    st.subheader("Research Question 3")

    st.write(
        "Which neighbourhoods have the highest "
        "numbers of recorded incidents?"
    )

    selected_region = st.selectbox(

        "Select Police Force",

        [
            "South Yorkshire",
            "West Yorkshire"
        ]

    )

    region_data = filtered_df[
        filtered_df["Police Force"] == selected_region
    ].copy()

    # Count records by neighbourhood
    hotspots = (

        region_data["LSOA name"]

        .value_counts()

        .head(15)

        .reset_index()

    )

    hotspots.columns = [
        "Neighbourhood",
        "Recorded Incidents"
    ]

    fig = px.bar(

        hotspots,

        x="Recorded Incidents",
        y="Neighbourhood",

        orientation="h",

        title="Top 15 LSOAs by Recorded Incidents"

    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Interactive Crime Location Map")

    map_data = region_data[
        ["Latitude", "Longitude"] # this uses latitude and longitude to plot crimes on the interactive map 
    ].copy()

    map_data["Latitude"] = pd.to_numeric(
        map_data["Latitude"],
        errors="coerce"
    )

    map_data["Longitude"] = pd.to_numeric(
        map_data["Longitude"],
        errors="coerce"
    )

    map_data = map_data.dropna()

    
    map_data = map_data[
        map_data["Latitude"].between(52, 55)
        & map_data["Longitude"].between(-3, 0)
    ] # this is to make sure the coordinates are valid for the map

    
    if len(map_data) > 5000: # sample of data

        map_data = map_data.sample(
            n=5000,
            random_state=42
        )

    if not map_data.empty:

        st.map(
            map_data,
            latitude="Latitude",
            longitude="Longitude"
        )

    else:

        st.warning(
            "No valid coordinates available."
        )

    st.caption(
        "Police.uk locations are approximate. "
        "The map does not identify exact offence addresses."
    )

    st.subheader("Geographical Analysis")

    st.write(
        "I used a map and bar chart to show which "
        "areas of South and West Yorkshire had "
        "the most recorded crime."
    )

    st.write(
        "This makes it easier to compare crime "
        "locations and identify areas with "
        "higher numbers of incidents."
    )

    st.write(
        "However, areas with more people may naturally "
        "have more recorded crime. The map locations "
        "are also approximate, not exact addresses."
    )

# Statistical crime analysis tab 4

with tab4:

    st.header("Statistical Crime Analysis")

    st.write(
        "This section looks at whether different "
        "types of crime are recorded more often "
        "in South or West Yorkshire."
    )

    st.subheader("Chi-Square Test")

    st.write(
        "I used a chi-square test to check whether "
        "crime types and police force areas are linked. "
        "This test is useful for comparing categories "
        "(The Pennsylvania State University, n.d.)."
    )

    st.write(
        "The test checks whether the differences "
        "between the two areas could be explained "
        "by chance."
    )

    st.write(
        "I used a 5% significance level (0.05) "
        "to help decide whether there is enough "
        "statistical evidence of a difference."
    )

    # Hypotheses
    st.subheader("What Are We Testing?")

    st.write(
        "**H0:** Crime type and police force area "
        "are not associated."
    )

    st.write(
        "**H1:** Crime type and police force area "
        "are associated."
    )

    # Create comparison table     
    contingency = pd.crosstab(
        filtered_df["Crime type"],
        filtered_df["Police Force"]
    )

    st.dataframe(contingency)

    # Perform chi-square test
    if (
        contingency.shape[0] >= 2
        and contingency.shape[1] == 2
    ):

        chi2, p_value, dof, expected = (
            chi2_contingency(contingency)
        )

        n = contingency.to_numpy().sum()

        cramers_v = np.sqrt(
            chi2 / (
                n * min(
                    contingency.shape[0] - 1,
                    contingency.shape[1] - 1         # I have used Cramer's V to measure the strength of the relationship.
        # Values closer to zero suggest a weaker association.
                )
            )
        )

        # Display results
        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Chi-Square",
                f"{chi2:.2f}"
            )

        with c2:
            st.metric(
                "P-Value",
                f"{p_value:.4g}"
            )

        with c3:
            st.metric(
                "Cramér's V",
                f"{cramers_v:.3f}"
            )

        # Explain results
        st.subheader("What Do These Results Mean?")

                # the p-value below 0.05 suggests statistical evidence
        # of a relationship between crime type and police force.
        # This does not explain what causes the relationship.

        if p_value < 0.05:

            st.success(
                "The results suggest there is a "
                "statistical link between crime type "
                "and police force area."
            )

        else:

            st.info(
                "There is not enough evidence to say "
                "that crime types differ significantly "
                "between South and West Yorkshire."
            )

        # Explain the strength of the difference
        st.write(
            f"Cramér's V: {cramers_v:.3f}. "
            "This shows how different the crime patterns "
            "are between the two areas. "
            "A value closer to 0 means the patterns are "
            "more similar, while a value closer to 1 "
            "suggests a stronger difference."
        )

        # Check whether the results are reliable
        if (expected < 5).any():
            st.warning(
                "Some crime types have very few records, "
                "so the results may be less reliable."
            )

        # Explain the main limitation
        st.caption(
            "These results compare recorded crime patterns "
            "in October 2026. They do not tell us why "
            "crime happens or which area is safer."
        )

    else:

        st.warning(
            "Select at least two crime categories "
            "with records from both police forces."
        )

# Data preparation and cleaning tab 5

with tab5:

    st.subheader("Data Preparation and Cleaning")

    st.write(
        "This section examines the quality of the "
        "original datasets and documents how the "
        "data is prepared for analysis."
    )

    cleaning_results = []

    for region, dataset in [
        ("South Yorkshire", south),
        ("West Yorkshire", west)
    ]:

        latitude = pd.to_numeric(
            dataset["Latitude"],
            errors="coerce"
        )

        longitude = pd.to_numeric(
            dataset["Longitude"],
            errors="coerce"
        )

        valid_coordinates = (
            latitude.between(52, 55)
            & longitude.between(-3, 0)
        )

        cleaning_results.append({

            "Police Force": region,

            "Original Records": len(dataset),

            "Missing Crime Types": int(
                dataset["Crime type"].isna().sum()
            ),

            "Missing LSOA": int(
                dataset["LSOA name"].isna().sum()
            ),

            "Invalid Map Coordinates": int(
                (~valid_coordinates).sum()
            ),

            "Duplicate Rows": int(
                dataset.duplicated().sum()
            )

        })

    cleaning_summary = pd.DataFrame(
        cleaning_results
    )

    st.dataframe(
        cleaning_summary,
        use_container_width=True
    )

    st.subheader("Data Preparation Process")

    st.markdown("""
    **Step 1: Data Collection**

    Two Police.uk street-level crime datasets were
    obtained for October 2026.

    **Step 2: Data Validation**

    Column names and required variables were checked.

    **Step 3: Missing Values**

    Missing crime categories, neighbourhoods and
    coordinates were identified.

    **Step 4: Data Transformation**

    A police force identifier was added to each
    dataset before combining them using Pandas.

    **Step 5: Geographical Preparation**

    Latitude and longitude were converted to numeric
    values. Invalid coordinates were excluded from
    the map but retained in the overall crime counts.

    **Step 6: Duplicate Records**

    Duplicate rows were identified but not automatically
    deleted because separate incidents may share
    identical published details.

    **Step 7: Data Filtering**

    Interactive filters allow users to select crime
    categories and months without modifying the
    original datasets.
    """)

    st.download_button(
        "Download Data Quality Report",
        data=cleaning_summary.to_csv(
            index=False
        ).encode("utf-8-sig"),
        file_name="data_quality_report.csv",
        mime="text/csv"
    )




# legal, ethical, equality and diversity review tab 6 

with tab6:

    st.header("Legal, Ethical, Equality and Diversity Review")

    st.write(
        "This section evaluates the responsible use "
        "of Police.uk crime data in the comparison "
        "of South Yorkshire and West Yorkshire."
    )

    st.subheader("1. Legal Considerations")

    st.write(
        "The datasets were obtained from Police.uk, "
        "which publishes open crime statistics under "
        "the Open Government Licence version 3.0."
    )

    st.write(
        "The licence allows reuse of the information "
        "subject to its conditions, including attribution "
        "to the original source."
    )

    st.write(
        "The UK GDPR and Data Protection Act 2018 "
        "are relevant when assessing whether information "
        "could identify individuals."
    )

    st.success(
        "Action taken: The investigation uses the "
        "published street-level datasets without "
        "attempting to identify victims, suspects "
        "or individual households."
    )

    st.subheader("2. Ethical Considerations")

    st.write(
        "Although the datasets are publicly available, "
        "crime information must be presented responsibly."
    )

    st.write(
        "Police.uk provides anonymised geographical "
        "coordinates rather than exact crime addresses."
    )

    st.write(
        "Publishing misleading conclusions about crime "
        "could negatively affect how neighbourhoods "
        "and communities are perceived."
    )

    st.success(
        "Action taken: The dashboard explains that "
        "crime locations are approximate and avoids "
        "identifying individual people or properties."
    )

    st.subheader("3. Equality Considerations")

    st.write(
        "The Equality Act 2010 provides protections "
        "against discrimination based on protected "
        "characteristics."
    )

    st.write(
        "Crime statistics should not be used to make "
        "unsupported assumptions about people based "
        "on ethnicity, religion, disability, age "
        "or other protected characteristics."
    )

    st.success(
        "Action taken: The investigation compares "
        "police force areas and recorded crime categories "
        "without attributing criminal behaviour "
        "to demographic groups."
    )

    st.subheader("4. Diversity and Representation")

    st.write(
        "South Yorkshire and West Yorkshire differ "
        "in population size, geographical characteristics "
        "and local circumstances."
    )

    st.write(
        "Recorded crime figures can also be influenced "
        "by reporting behaviour and policing practices."
    )

    st.write(
        "Therefore, differences in recorded incidents "
        "do not necessarily represent differences "
        "in the actual risk of experiencing crime."
    )

    st.success(
        "Action taken: The dashboard clearly identifies "
        "its figures as recorded incident counts "
        "rather than population-adjusted crime rates."
    )

    st.subheader("5. Accessibility")

    st.write(
        "The dashboard uses labelled charts, "
        "written explanations and numerical summaries "
        "to help users understand the findings."
    )

    st.write(
        "Accessibility is important because users "
        "may have different levels of statistical "
        "knowledge or visual accessibility needs."
    )


    st.subheader("6. Research Limitations")

    st.markdown("""
    - The supplied datasets cover October 2026 only.
    - Unreported incidents are not included.
    - Police recording practices may differ.
    - Raw counts do not account for population size.
    - Published crime locations are approximate.
    - Missing outcomes do not necessarily indicate
      unsuccessful investigations.
    - Statistical association does not prove causation.
    """)

    st.write(
    "Police-recorded crime statistics have limitations "
    "relating to reporting behaviour, recording practices "
    "and differences in data coverage "
    "(Office for National Statistics, 2026)."
)

    st.subheader("Overall Ethical Evaluation")

    st.write(
        "The investigation uses publicly released "
        "crime statistics to examine differences "
        "between two police force areas."
    )

    st.write(
        "The main ethical risks concern privacy, "
        "misinterpretation of crime statistics "
        "and potential unfair representation "
        "of communities."
    )

    st.write(
        "These risks have been addressed through "
        "the use of published anonymised data, "
        "clear explanations of limitations "
        "and cautious interpretation of findings."
    )

    st.subheader("References")

    st.markdown("""
    Home Office. (n.d.). *About data.police.uk*.
    Police.uk. https://data.police.uk/about/

    Information Commissioner's Office. (2025).
    *Anonymisation*.
    https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-sharing/anonymisation/

    Office for National Statistics. (2026, July 23).
    *Crime in England and Wales QMI*.
    https://www.ons.gov.uk/peoplepopulationandcommunity/crimeandjustice/methodologies/crimeinenglandandwalesqmi

    The Pennsylvania State University. (n.d.).
    *8 chi-square test for independence*.
    https://online.stat.psu.edu/stat500/Lesson08

    Women and Equalities Unit. (2026).
    *Equality Act 2010: Guidance*.
    https://www.gov.uk/guidance/equality-act-2010-guidance
    """)


# key findings and conclusions tab 7

with tab7:

    st.header("Key Findings and Conclusions")

    st.write(
        "This section summarises the main findings "
        "from the South Yorkshire and West Yorkshire "
        "crime datasets."
    )

# research question 1

    st.subheader("Research Question 1")

    st.write(
        "How do recorded crime volumes compare "
        "between South and West Yorkshire?"
    )

    st.write(
        f"South Yorkshire recorded {south_count:,} "
        f"incidents in the selected data."
    )

    st.write(
        f"West Yorkshire recorded {west_count:,} "
        f"incidents in the selected data."
    )

    if south_count > 0:

        percentage_difference = (
            (west_count - south_count)
            / south_count
        ) * 100

        st.info(
            f"West Yorkshire recorded "
            f"{percentage_difference:+.1f}% "
            f"more incidents relative to South Yorkshire."
        )

    else:

        st.info(
            "A percentage comparison is unavailable "
            "because South Yorkshire has zero "
            "records for the selected filters."
        )

    st.write(
        "However, raw crime totals do not account "
        "for differences in population size."
    )

# research question 2

    st.subheader("Research Question 2")

    st.write(
        "How do recorded crime categories differ "
        "between the two police forces?"
    )

    for region in [
        "South Yorkshire",
        "West Yorkshire"
    ]:

        region_data = filtered_df[
            filtered_df["Police Force"] == region
        ]

        if not region_data.empty:

            top_crime = (
                region_data["Crime type"]
                .value_counts()
            )

            crime_name = top_crime.index[0]
            crime_count = top_crime.iloc[0]

            percentage = (
                crime_count / len(region_data)
            ) * 100

            st.write(
                f"**{region}:** The most frequently "
                f"recorded category was {crime_name}, "
                f"with {crime_count:,} records "
                f"({percentage:.1f}% of the selected total)."
            )

        else:

            st.write(
                f"No records are available for "
                f"{region} under the selected filters."
            )

    st.write(
        "The crime category charts and chi-square "
        "test provide further evidence about "
        "differences between the two areas."
    )

# research question 3

    st.subheader("Research Question 3")

    st.write(
        "Which neighbourhoods have the highest "
        "numbers of recorded incidents?"
    )

    for region in [
        "South Yorkshire",
        "West Yorkshire"
    ]:

        region_data = filtered_df[
            filtered_df["Police Force"] == region
        ]

        top_locations = (
            region_data["LSOA name"]
            .dropna()
            .value_counts()
        )

        if not top_locations.empty:

            location = top_locations.index[0]
            count = top_locations.iloc[0]

            st.write(
                f"**{region}:** {location} had "
                f"the highest recorded count, "
                f"with {count:,} incidents."
            )

        else:

            st.write(
                f"No neighbourhood data is available "
                f"for {region} under the selected filters."
            )

# overall conclusion

    st.subheader("Overall Conclusion")

    st.success(
        "The analysis identifies differences in "
        "recorded crime volumes, crime categories "
        "and geographical distributions between "
        "South Yorkshire and West Yorkshire."
    )

    st.warning(
        "These findings must be interpreted carefully. "
        "The datasets cover October 2026 only, "
        "recorded crime does not include every incident, "
        "and raw counts do not account for population "
        "differences. The geographical data also uses "
        "approximate published locations."
    )

    st.subheader("Evaluation of the Investigation")

    st.write(
        "The investigation successfully compared "
        "recorded crime volumes, crime categories "
        "and geographical distributions between "
        "South Yorkshire and West Yorkshire."
    )

    st.write(
        "Descriptive statistics provided an accessible "
        "summary of the datasets, while the chi-square "
        "test allowed differences in crime category "
        "distributions to be investigated statistically."
    )

    st.write(
        "The main limitation is that the supplied "
        "datasets cover only October 2026. "
        "Consequently, longer-term crime trends "
        "cannot be established."
    )

    st.write(
        "Future research could include additional "
        "months of crime data and population estimates "
        "to calculate comparable crime rates "
        "per 100,000 residents."
    )

# sensitivity analysis tab 8 

with tab8:

    st.header("Sensitivity Analysis")

    st.write(
        "This analysis examines whether excluding "
        "anti-social behaviour changes the relationship "
        "between police force and recorded crime category."
    )

    # Original dataset
    original_data = filtered_df.copy()

    # Dataset excluding anti-social behaviour
    adjusted_data = filtered_df[
        filtered_df["Crime type"] != "Anti-social behaviour"
    ].copy()

# compare totals

    original_counts = (
        original_data.groupby("Police Force")
        .size()
    )

    adjusted_counts = (
        adjusted_data.groupby("Police Force")
        .size()
    )

    comparison = pd.DataFrame({

        "Police Force": [
            "South Yorkshire",
            "West Yorkshire"
        ],

        "All Categories": [
            original_counts.get("South Yorkshire", 0),
            original_counts.get("West Yorkshire", 0)
        ],

        "Excluding ASB": [
            adjusted_counts.get("South Yorkshire", 0),
            adjusted_counts.get("West Yorkshire", 0)
        ]

    })

    st.subheader("Recorded Incident Comparison")

    st.dataframe(
        comparison,
        use_container_width=True
    )

    fig = px.bar(
        comparison,
        x="Police Force",
        y=["All Categories", "Excluding ASB"],
        barmode="group",
        title="Effect of Excluding Anti-Social Behaviour"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

 # the chi square comparision 

    st.subheader("Chi-Square Comparison")

    def calculate_chi_square(dataset):

        table = pd.crosstab(
            dataset["Crime type"],
            dataset["Police Force"]
        )

        if (
            table.shape[0] < 2
            or table.shape[1] < 2
        ):
            return None

        chi2, p_value, dof, expected = (
            chi2_contingency(table)
        )

        n = table.to_numpy().sum()

        cramers_v = np.sqrt(
            chi2 / (
                n * min(
                    table.shape[0] - 1,
                    table.shape[1] - 1
                )
            )
        )

        return {
            "Chi-Square": chi2,
            "P-Value": p_value,
            "Cramer's V": cramers_v,
            "Minimum Expected Count": expected.min()
        }

    original_result = calculate_chi_square(
        original_data
    )

    adjusted_result = calculate_chi_square(
        adjusted_data
    )

    if original_result and adjusted_result:

        results = pd.DataFrame({

            "Analysis": [
                "All Categories",
                "Excluding ASB"
            ],

            "Chi-Square": [
                original_result["Chi-Square"],
                adjusted_result["Chi-Square"]
            ],

            "P-Value": [
                original_result["P-Value"],
                adjusted_result["P-Value"]
            ],

            "Cramer's V": [
                original_result["Cramer's V"],
                adjusted_result["Cramer's V"]
            ]

        })

        st.dataframe(
            results,
            use_container_width=True
        )

        if (
            original_result["Minimum Expected Count"] < 5
            or adjusted_result["Minimum Expected Count"] < 5
        ):
            st.warning(
                "Some expected frequencies are below five, "
                "so the chi-square approximation may be unreliable."
            )

        st.subheader("Interpretation")

        difference = abs(
            original_result["Cramer's V"]
            - adjusted_result["Cramer's V"]
        )

        st.write(
            f"The absolute difference in Cramér's V "
            f"between the two analyses is {difference:.3f}."
        )

        st.write(
            "Comparing these results helps assess whether "
            "the observed association is sensitive to "
            "including anti-social behaviour."
        )

        st.write(
            "A change in Cramér's V indicates that "
            "the measured association depends partly "
            "on which categories are included. "
            "This does not establish causation."
        )

    else:

        st.warning(
            "Not enough categories or police force "
            "records are available for both tests."
        )

    st.subheader("Why This Method Was Chosen")

    st.write(
        "Sensitivity analysis was selected to evaluate "
        "how the inclusion or exclusion of a category "
        "affects the statistical conclusions."
    )

    st.write(
        "This provides a robustness check rather than "
        "relying on a single statistical result."
    )

    st.caption(
        "The analysis uses the currently selected filters. "
        "If anti-social behaviour is already excluded, "
        "both datasets will be identical."
    )