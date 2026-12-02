# 🚦 Bangalore Traffic Intelligence

## 📌 Project Overview

Bangalore Traffic Intelligence is a data analytics project designed to analyse road accidents, traffic volume, congestion patterns and traffic-related conditions across Bangalore.

The project combines Python, MySQL, Machine Learning and Power BI to transform traffic-related datasets into meaningful analytical insights.

The master dataset is created by combining two publicly available Kaggle datasets with additional traffic-related demonstration columns and values manually created by the developer.

The project focuses on understanding accident patterns, identifying accident-prone areas, analysing traffic conditions and demonstrating accident-count prediction using Machine Learning.

---

## 🎯 Objectives

- Analyse traffic and road accident patterns across Bangalore.
- Identify areas and roads with higher recorded accident counts.
- Examine accident trends based on time, weather and vehicle categories.
- Analyse traffic volume and congestion levels.
- Perform data analysis using Python and SQL.
- Build a Linear Regression model to estimate accident counts.
- Evaluate model performance using appropriate metrics.
- Develop an interactive Power BI dashboard.
- Present meaningful traffic-related insights through data visualisation.

---

## 🛠️ Tools & Technologies

| Technology | Purpose |
|---|---|
| Python | Data analysis and preprocessing |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualisation |
| Seaborn | Statistical visualisation |
| Scikit-learn | Machine Learning |
| MySQL | Database management and SQL analysis |
| Power BI | Interactive dashboard |

### Machine Learning Algorithm

- Linear Regression (Baseline Prediction Model)

---

## 📂 Dataset

The project uses two Kaggle datasets:

1. `Banglore_traffic_Dataset.csv`
2. `bangalore_routes.csv`

These datasets are combined to create:

**`bangalore_traffic_master.csv`**

The master dataset also contains additional traffic-related columns populated with manually created demonstration data.

### Important Dataset Information

The master dataset contains two types of information:

- Original information obtained from the two Kaggle datasets.
- Additional demonstration data created by the developer based on relevant traffic-related scenarios.

The demonstration data is intended for analytical and project demonstration purposes. It should not be interpreted as independently verified real-world Bangalore traffic observations.

### Main Dataset Attributes

| Attribute | Description |
|---|---|
| Date | Traffic record date |
| Area | Area name |
| Road | Road name |
| Zone Type | Classification of the zone |
| Road Type | Category of road |
| Traffic Volume | Recorded traffic volume |
| Average Speed | Average vehicle speed |
| Congestion Level | Traffic congestion percentage |
| Accident Count | Number of recorded accidents |
| Accident Severity | Accident severity category |
| Vehicle Category | Vehicle classification |
| Primary Cause | Recorded primary accident cause |
| Weather Condition | Weather category |
| Accident Hour | Hour of accident |
| Day of Week | Day-wise information |
| Roadwork Active | Roadwork availability indicator |
| Fatalities | Number of fatalities |
| Serious Injuries | Number of serious injuries |
| Minor Injuries | Number of minor injuries |

---

## 🔄 Project Workflow

1. Data Collection – Collect two traffic-related datasets from Kaggle.
2. Dataset Integration – Combine the source datasets and additional demonstration attributes into a master dataset.
3. Data Inspection – Examine dataset structure, data types, missing values and duplicates.
4. Data Preprocessing – Clean and standardise the data using Python.
5. KPI Calculation – Calculate accident, fatality and injury indicators.
6. Exploratory Data Analysis – Analyse traffic and accident patterns.
7. SQL Analysis – Store and analyse the dataset using MySQL.
8. Predictive Modelling – Implement Linear Regression.
9. Model Evaluation – Evaluate predictions using R² and RMSE.
10. Dashboard Development – Visualise analytical results using Power BI.
11. Insights – Interpret the results to understand traffic-related patterns.

---

## 🧹 Data Preprocessing

Data preprocessing was performed using Python libraries such as Pandas and NumPy.

The following operations were implemented:

- Dataset inspection using `head()`, `info()` and `describe()`.
- Checking dataset dimensions.
- Identifying duplicate records.
- Examining missing values.
- Converting the date column into datetime format.
- Standardising zone type categories.
- Standardising primary accident cause categories.
- Converting roadwork status from Yes/No into numerical values (1/0).
- Preparing the dataset for further analysis.

---

## 📊 Exploratory Data Analysis (EDA)

EDA was performed using Pandas, Matplotlib and Seaborn.

### Visualisations Created

| No. | Analysis | Chart Type |
|---|---|---|
| 1 | Accident Count by Area | Bar Chart |
| 2 | Monthly Traffic Volume | Line Chart |
| 3 | Accident Count by Vehicle Category | Bar Chart |
| 4 | Accident Count by Primary Cause | Bar Chart |
| 5 | Congestion Level by Zone Type | Box Plot |
| 6 | Accident Count by Weather Condition | Bar Chart |
| 7 | Correlation Between Numerical Variables | Heatmap |
| 8 | Accident Count by Day and Hour | Heatmap |
| 9 | Accident Count by Accident Hour | Bar Chart |

### Key Performance Indicators (KPIs)

The following KPIs were calculated:

- Total Accidents
- Average Accidents
- Accident Rate
- Total Fatalities
- Fatalities Rate
- Total Serious Injuries
- Serious Injury Rate
- Total Minor Injuries
- Minor Injury Rate
- Area with the Highest Accident Count

---

## 🗄️ SQL Analysis – MySQL

The prepared dataset was integrated into MySQL.

**Database:** `bangalore_traffic_dataset`

**Table:** `traffic_dataset`

SQL was used to perform structured analysis and answer important business and traffic-related questions.

### SQL Questions

1. How many records are available, and what are the first and last dates?
2. Which are the top 3 areas with the highest accidents and fatalities?
3. Which 5 roads have the highest accident counts, and what are their average traffic volume and speed?
4. During which hours do accidents peak?
5. Which days of the week and months have the highest accident counts?
6. What is the average accident count per recorded day for each weather condition?
7. Do roads with active roadwork have higher congestion and accident counts?
8. What are the main causes of accidents, and which vehicle categories are involved most?
9. How are accidents distributed by severity, and which area-weather combinations have the highest serious injuries and fatalities?
10. Which 5 roads have both above-average traffic volume and high accident counts?

### SQL Concepts Used

- SELECT
- WHERE
- GROUP BY
- ORDER BY
- Aggregate Functions
- CASE Statements
- Subqueries
- HAVING
- LIMIT
- AVG(), SUM(), COUNT()

---

## 🤖 Machine Learning – Accident Count Prediction

A Linear Regression model was implemented to estimate accident counts using selected traffic-related attributes.

### Algorithm

**Linear Regression**

### Features Used

| Feature | Description |
|---|---|
| traffic_volume | Traffic volume |
| avg_speed_kmph | Average vehicle speed |
| congestion_level_pct | Congestion percentage |
| rainfall_mm | Rainfall measurement |
| visibility_km | Visibility distance |
| roadwork_active | Roadwork status |
| has_signal | Signal availability |

**Target Variable:** `accident_count`

### Model Development

- Selected relevant independent variables.
- Defined accident count as the target variable.
- Split the dataset into training and testing sets.
- Training data: 80%
- Testing data: 20%
- Used `random_state=42`.
- Trained the Linear Regression model.
- Generated predictions using test data.

### Model Evaluation

The following evaluation metrics were used:

- R² Score
- Root Mean Squared Error (RMSE)

An Actual vs Predicted scatter plot was also generated to compare model predictions with actual test values.

**Note:** The model is a baseline analytical demonstration. Its real-world predictive reliability requires validation using representative, independently collected traffic data.

---

## 📊 Power BI Dashboard

An interactive Power BI dashboard was developed to present traffic-related analysis and important indicators.

**Dashboard File:** [text](Bangalore_Traffic_Dashboard.pbix)

The dashboard provides a visual representation of the project's analytical information.

### Dashboard Preview

![Bangalore Traffic Intelligence Power BI Dashboard]
![alt text](image.png)

![alt text](image-1.png)

![alt text](image-2.png)

### Dashboard Components

The dashboard is intended to communicate:

- Traffic and accident KPIs.
- Area-wise accident analysis.
- Traffic-related patterns.
- Accident severity and injury information.
- Road and weather-related comparisons.
- Other insights available in the Power BI report.

---

## 💡 Key Analytical Questions

The project explores important questions such as:

- Which Bangalore areas have the highest recorded accident counts?
- Which roads experience higher accident counts?
- At what time do accidents occur more frequently?
- Which vehicle categories appear most frequently in accident records?
- How do weather conditions vary across accident records?
- What is the relationship between traffic volume and accident counts?
- How does congestion vary across different zone types?
- How do roadwork conditions compare with traffic congestion and accidents?

The conclusions should be supported by the actual analysis results rather than assumed findings.

---

## 🚀 Results

The project brings together:

- Two Kaggle datasets and additional demonstration attributes in one master dataset.
- Python-based data preprocessing and exploratory analysis.
- Nine analytical visualisations.
- Accident, fatality and injury KPI calculations.
- MySQL database integration.
- Ten groups of SQL analytical questions.
- A Linear Regression baseline prediction model.
- Model evaluation using R² and RMSE.
- An interactive Power BI dashboard.

---

## 🔮 Future Scope

- Integrate verified real-time Bangalore traffic information.
- Improve predictive performance using additional suitable Machine Learning algorithms.
- Validate prediction models using independently collected traffic data.
- Introduce geographic traffic analysis using reliable location coordinates.
- Develop an interactive web-based prediction application.
- Automate data updates and dashboard refresh.
- Expand traffic-related analysis with additional verified datasets.

---

## 📁 Project Structure

```text
bangalore-traffic-intelligence/
│
├── data/
│   └── bangalore_traffic_master.csv
│
├── python_code/
│   └── traffic_analysis.py
│
├── sql_queries/
│   └── traffic_analysis.sql
│
├── powerbi_dashboard/
│   └── Bangalore_Traffic_Dashboard.pbix
│
├── screenshots/
│   └── bangalore_traffic_dashboard.png
│
├── modules/
│
├── app.py
│
├── requirements.txt
│
└── README.md
```

*Adjust the folder names to match your actual GitHub repository.*

---

## ⚙️ Installation and Execution

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd bangalore-traffic-intelligence
```

### 2. Install required libraries

```bash
pip install pandas numpy matplotlib seaborn scikit-learn mysql-connector-python sqlalchemy pymysql streamlit
```

### 3. Configure MySQL

- Install MySQL.
- Create the database `bangalore_traffic_dataset`.
- Configure your database connection securely.
- Load the prepared dataset into the `traffic_dataset` table.

### 4. Run Python analysis

```bash
python python_code/traffic_analysis.py
```

### 5. Open Power BI Dashboard

Open `Bangalore_Traffic_Dashboard.pbix` using Power BI Desktop.

Configure the data source if required.

### 6. Run Streamlit Application

```bash
streamlit run app.py
```

---

## ⚠️ Research Limitations

- The original datasets are obtained from Kaggle.
- Additional demonstration columns contain manually created values.
- The master dataset is not an official or independently verified Bangalore traffic database.
- Missing-value treatment and category standardisation may influence analytical results.
- Linear Regression predictions require further validation before real-world use.
- The project does not provide live traffic monitoring unless connected to a verified real-time data source.

---

## 💡 Conclusion

Bangalore Traffic Intelligence demonstrates how Python, SQL, Machine Learning and Power BI can be integrated to analyse traffic-related information.

By combining multiple datasets, performing data preprocessing, exploring traffic patterns, executing SQL queries and developing a predictive model, the project demonstrates the practical application of data analytics in understanding urban traffic challenges.

The Power BI dashboard provides an interactive way to explore the analytical results and communicate relevant insights.

---

## 👨‍💻 Author

**Mohammed Kaif Sayed**

Data Analytics Project

