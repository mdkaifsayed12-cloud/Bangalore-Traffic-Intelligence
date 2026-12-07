# -------------------------------------------------
#               Importing Liabraries
# -------------------------------------------------
import numpy as np 
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns 
import mysql.connector 


# -------------------------------------------------
#               Loading Dataset
# -------------------------------------------------
df=pd.read_csv("data/bangalore_traffic_master.csv")

print(df.head(3))
print(df.info())
print(df.shape)
print(df.describe())
print(df.duplicated().sum())
print("Shape:",df.shape)
print("Missing Values:",df.columns.isnull().sum()) 
print("Duplicate:",df.duplicated().sum())

# Converting date into datetime
df["date"]=pd.to_datetime(df["date"],format="%d-%m-%Y")

# Converting Accident Hour Missing Values into zero
df["accident_hour"]=df["accident_hour"].fillna(0)
 
# Renaming the rows in proper format for zone type
zone_map = {
    "Commercial/Residential":    "Residential",
    "Residential/Commercial":    "Residential",
    "Residential/Airport route": "Residential",
    "IT/Commercial":             "IT Hub",
    "IT Hub":                    "IT Hub",
    "Industrial/Residential":    "Industrial",
    "IT/Industrial":             "Industrial",
    "Industrial":                "Industrial",
    "Commercial":                "Commercial",
    "CBD":                       "Commercial",
}
df["zone_type"] = df["zone_type"].map(zone_map)

# Renaming the rows in proper format for Primary Cause
causes_map= {
    'No accident':'No accident',
    'Wrong-side / lane indiscipline':'Wrong-side',
    'Signal violation':'Signal violation',
    'Distracted driving':'Distracted driving',
    'Poor visibility':'Poor visibility',
    'Wet / slippery road':'Wet road',
    'Over-speeding':'Over-speeding',
    'Tailgating / sudden braking':'sudden braking',
    'Pedestrian crossing' :'Pedestrian crossing',
    'Road defect / roadwork':'roadwork'
}
df["primary_cause"]=df["primary_cause"].map(causes_map)
df["primary_cause"] = df["primary_cause"].fillna("Drunk driving")

# Changing the string rows into integer 
df["roadwork_active"]=df["roadwork_active"].map({"Yes":1,"No":0})

# Calculating value count for each column 
for col in ["area","road","zone_type","road_type"]:
    print(f"\n{col}:\n", df[col].value_counts())

# ---------------------------------------------------------------------------------------
#                                 Calculating KPIs
# -------------------------------------------------------------------------------------

# Calculating Total Accident, Avg Accident, Accident Rate
total_Accident=df["accident_count"].sum()
avg_Accident=df["accident_count"].mean()
accident_rate=(df["accident_count"]>0).mean()*100

# Calculating Total Fatalities
total_fatalities=df["fatalities"].sum()

# Calculating Fatalities Rate
fatalities_rate=total_fatalities/total_Accident*100

# Calculating Total Serious Injuries and rate
total_serious_injuries=df["serious_injuries"].sum()
serious_injuries_rate=df["serious_injuries"].sum()/total_Accident*100

# Calculating Total Minor Injuries and rate
total_minor_injuries=df["minor_injuries"].sum()
minor_injuries_rate=df["minor_injuries"].sum()/total_Accident*100

# Calculating Most Accident Area
worst_area=df.groupby("area")["accident_count"].sum().idxmax()

print(f"Total_Accident:{total_Accident:,}")
print(f"Average_Accident:{avg_Accident:.2f}")
print(f"Accident_Rate:{accident_rate:.2f}%")
print(f"Total_Fatalities:{total_fatalities:.2f}")
print(f"Fatalities_Rate:{fatalities_rate:.2f}%")
print(f"Total_Serious_Injuries:{total_serious_injuries:,}")
print(f"Serious_Injuries_Rate:{serious_injuries_rate:.2f}%")
print(f"Total_Minor_Injuries:{total_minor_injuries:,}")
print(f"Minor_Injuries_Rate:{minor_injuries_rate:.2f}%")
print(f"Worst_Area: {worst_area}")  

# -------------------------------------------------------------------------------------
#                      Analysing data by groupby function
# -------------------------------------------------------------------------------------

# Calculating Area wise Total_Accident_Count
Area_Accident_count=df.groupby("area")["accident_count"].sum()

# Calculating Peak_Hour wise Accident_Count
Peak_Hour_Accident_Count=df.groupby("typical_peak_hour")["accident_count"].sum()

# Calculating Weather_Condition wise Accident_Count
Weather_Condition_Accident_Count=df.groupby("weather_condition")["accident_count"].sum()

# Calculating Avg_Speed wise Accident_Severity
Avg_Speed_Accident_Severity=df.groupby("accident_severity")["avg_speed_kmph"].mean().round(2)

# Calculating Road_type wise Accident_count
Road_type_Accident_count=df.groupby("road_type")["accident_count"].sum()

print("\n Area wise Accident_Count:",Area_Accident_count)
print("\nPeak_Hour wise Accident_Count:",Peak_Hour_Accident_Count)
print("\nWeather_Condition wise Accident_Count:",Weather_Condition_Accident_Count)
print("\nAvg_Speed wise Accident_Severity:",Avg_Speed_Accident_Severity)
print("\nRoad_type wise Accident_count:",Road_type_Accident_count)


# -------------------------------------------------------------------------------------
        # Data Visualization                            
# -------------------------------------------------------------------------------------
# Chart 1: Accident By Area 
aac=df.groupby("area")["accident_count"].sum().reset_index().sort_values("accident_count",ascending=False)
sns.barplot(data=aac,x="accident_count",y="area")
plt.title("Area wise Total_Accident_Count")
plt.xlabel("Accident Count")
plt.ylabel("Area")
plt.show()

# Chart 2:Monthly Traffic Volume 
sns.lineplot(data=df,x="month",y="traffic_volume")
plt.title("Monthly Traffic Volume")
plt.xlabel("Month")
plt.ylabel("Traffic Volume")
plt.show()

# Chart 3: Accident Count by vehicle category
acc=df[df["accident_count"]>0]
plt.figure(figsize=(10,5))
pcvc=acc.groupby("vehicle_category")["accident_count"].sum().reset_index().sort_values("accident_count",ascending=False)
sns.barplot(data=pcvc,x="vehicle_category",y="accident_count")
plt.title("Accident count by vehicle category")
plt.xlabel("Vehicle Category")
plt.ylabel("Accident Count")
plt.tight_layout()
plt.show()


# Chart 4: Accident Count by primary causes
acc=df[df["accident_count"]>0]
plt.figure(figsize=(14,7))
acpc=acc.groupby("primary_cause")["accident_count"].sum().reset_index().sort_values("accident_count",ascending=False)
sns.barplot(data=acpc,x="primary_cause",y="accident_count")
plt.title(" Accident Count by primary causes")
plt.xlabel("Primary Cause")
plt.ylabel("Accident Count")
plt.tight_layout()
plt.show()

# Chart 5: Congestion Level by Zone Type
plt.figure(figsize=(10,5))
sns.boxplot(data=df, x="zone_type", y="congestion_level_pct")
plt.title("Congestion Level by Zone Type")
plt.xlabel("Zone Type")
plt.ylabel("Congestion Level (%)")
plt.tight_layout()
plt.show()

# Chart 6: Accident Count by Weather Condition 
acc=df[df["accident_count"]>0]
plt.figure(figsize=(10,5))
acwc=acc.groupby("weather_condition")["accident_count"].sum().reset_index().sort_values("accident_count",ascending=False)
sns.barplot(data=acwc,x="weather_condition",y="accident_count")
plt.title("Accident Count by Weather Condition")
plt.xlabel("Weather Condition")
plt.ylabel("Accident Count")
plt.tight_layout()
plt.show()

# Chart 7: Correlation heatmap
num_col=['avg_speed_kmph',
       'congestion_level_pct', 'roadwork_active','temperature_c', 'humidity_pct', 'rainfall_mm',
       'visibility_km', 'wind_speed_kmph']

plt.figure(figsize=(10,6))
sns.heatmap(df[num_col].corr(),annot=True,cmap="coolwarm")
plt.title("Correlation heatmap")
plt.tight_layout()
plt.show()

# Chart 8:Accident by day and hour 
day_order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

acc=df[df["accident_count"]>0]
pt=(acc.pivot_table(index="day_of_week", columns="accident_hour",
                      values="accident_count", aggfunc="sum")  .reindex(day_order))
plt.figure(figsize=(13,5))
sns.heatmap(pt,cmap="coolwarm", annot=True)
plt.title("Accident Count by Day of Week and Hour")
plt.xlabel("Accident Hour")
plt.ylabel("Day of Week")
plt.tight_layout()
plt.show()

# Chart 9: Total Number of Accident by  Accident Hour
acc=df[df["accident_count"]>0]
hour = acc.groupby("accident_hour")["accident_count"].sum().reset_index()

plt.figure(figsize=(10,5))
sns.barplot(data=hour, x="accident_hour", y="accident_count", color="pink")
plt.title("Accident Count by Hour of Day")
plt.xlabel("Accident Hour")
plt.ylabel("Total Accident Count")
plt.tight_layout()
plt.show()


# -------------------------------------------------------------------------------------
#                                Linear Regression
# -------------------------------------------------------------------------------------
from sklearn.model_selection  import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score
from sklearn.metrics import mean_squared_error

features = ["traffic_volume", "avg_speed_kmph", "congestion_level_pct", "rainfall_mm",
            "visibility_km", "roadwork_active","has_signal"]
X=df[features]
y=df["accident_count"]

X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,random_state=42)

Model=LinearRegression().fit(X_train,y_train)
pred=Model.predict(X_test)

r2=r2_score(y_test,pred)
rmse=np.sqrt(mean_squared_error(y_test,pred))

print("\n----------Linear Regression Model-----------")
print(f"Intercept: {Model.intercept_}")
print(pd.Series(Model.coef_, index=features))
print(f"R.Squared: {r2:.2f}")
print(f"RMSE: {rmse:.2f}")


# Actual vs Predicted Graph

plt.figure(figsize=(7,6))
sns.scatterplot(x=y_test, y=pred, alpha=0.3)

# perfect-fit reference line
lims = [min(y_test.min(), pred.min()), max(y_test.max(), pred.max())]
plt.plot(lims, lims, color="red", linestyle="--", label='Perfect Fit')

plt.title("Actual vs Predicted Accident Count")
plt.xlabel("Actual Accident Count")
plt.ylabel("Predicted Accident Count")
plt.tight_layout()
plt.legend()
plt.show()

# -------------------------------------------------------------------------------------
#                           Converting Cleaned CSV File
# -------------------------------------------------------------------------------------
# df.to_csv("Bangalore_traffic_cleaned.csv", index=False)


# -------------------------------------------------------------------------------------
#                             Connecting to MYSQL
# -------------------------------------------------------------------------------------

db=mysql.connector.connect(
    host= "localhost",
    username="root",
    password="YourPasswordHere",  # Replace with your actual MySQL password
    database="bangalore_traffic_dataset"
)
cur=db.cursor()


# # # Create database
# cur.execute("CREATE DATABASE IF NOT EXISTS bangalore_traffic_dataset")
# cur.execute("Use bangalore_traffic_dataset")




from urllib.parse import quote_plus
from sqlalchemy import create_engine

username = "root"
password = quote_plus("Enter_your_password")   
host = "localhost"
port = 3306
database = "bangalore_traffic_dataset"

engine = create_engine(f"mysql+pymysql://{username}:{password}@{host}:{port}/{database}")

table_name="traffic_dataset"
df.to_sql(table_name, engine, if_exists="replace", index=False)

print("Done! Rows inserted:", len(df),engine)

# -------------------------------------------------------------------------------------
#                                 RUN SQL QUERIES
# -------------------------------------------------------------------------------------
# Q1:How many records are in the dataset, and what are the first and last dates?
print("\n How many records are in the dataset, and what are the first and last dates?")
cur.execute("""
select count(*) as Total_Records,
min(date) as First_date,
max(date) as last_date
from traffic_dataset
""")
rows=cur.fetchall()
cols= [c[0] for c in cur.description]
result1=pd.DataFrame(rows,columns=cols)
print(result1)

# Q2:Top 3 Areas with high Accident and Fatalities
print("\nTop 3 Areas with high Accident and Fatalities")
cur.execute("""
select area ,
sum(accident_count) as Total_Accident, sum(fatalities) as Total_Fatalities
from traffic_dataset
group by area 
order by Total_Accident desc
limit 3;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result2= pd.DataFrame(rows, columns=cols)
print(result2)

# Q3: Which 5 roads are the most accident-prone, and what are their average traffic volume and speed?
print("\nWhich 5 roads are the most accident-prone, and what are their average traffic volume and speed?")
cur.execute("""select area,
road,
sum(accident_count) as Total_Accident,
round(avg(traffic_volume),0) as Avg_Traffic_Volume,
round(avg(avg_speed_kmph),1) as Avg_Speed_kmph
from traffic_dataset
group by area , road
order by Total_Accident desc
limit 5;""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result3= pd.DataFrame(rows, columns=cols)
print(result3)

#Q4: At which hours do accidents peak?
print("\n At which hours do accidents peak?")
cur.execute("""
select accident_hour,
sum(accident_count) as Total_Accident
from traffic_dataset
where accident_count > 0
group by accident_hour 
order by Total_Accident desc;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result4= pd.DataFrame(rows, columns=cols)
print(result4)

# Q5: Which days of the week and which months have the most accidents?
print("\nWhich days of the week have the most accidents?")
cur.execute("""select day_of_week,sum(accident_count) as Total_Accident
from traffic_dataset 
group by day_of_week
order by Total_Accident desc;""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result5_1= pd.DataFrame(rows, columns=cols)
print(result5_1)

# Which days of the week have the most accidents?
print("\nWhich days of the week have the most accidents?")
cur.execute("""select month ,sum(accident_count) as Total_Accident
from traffic_dataset 
group by month 
order by Total_Accident desc;""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result5_2= pd.DataFrame(rows, columns=cols)
print(result5_2)

# Q6: What is the average number of accidents per day in each weather condition (Clear, Rain, Fog, Overcast, Windy)?
print("\nWhat is the average number of accidents per day in each weather condition (Clear, Rain, Fog, Overcast, Windy)")
cur.execute("""
select weather_condition,
count(day_of_week) as Day_Recorded
,avg(accident_count) Average_Accident_Per_Day
from traffic_dataset
group by  weather_condition
order by Average_Accident_Per_Day desc;""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result6= pd.DataFrame(rows, columns=cols)
print(result6)

# Q7: Do roads with active roadwork have higher congestion and more accidents than roads without it?
print("\nDo roads with active roadwork have higher congestion and more accidents than roads without it")
cur.execute("""
select case when roadwork_active = 1 then 'Roadwork Active'
else 'No Roadwork' end as Roadwork_Status,
road, round(avg(congestion_level_pct),2) as avg_congestion,
round(avg(accident_count),2) as avg_accident_count
from traffic_dataset

group by road,Roadwork_Status
order by road, Roadwork_Status desc;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result7= pd.DataFrame(rows, columns=cols)
print(result7)

# Q8: What are the main causes of accidents, and which vehicle types are involved most?
# Main causes of Accident
print("\nMain causes of Accident")
cur.execute("""
select primary_cause,
sum(accident_count) as Total_Accident
from traffic_dataset
where accident_count >0
group by primary_cause 
order by Total_Accident desc;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result8_1= pd.DataFrame(rows, columns=cols)
print(result8_1)

# vehicle type involved most
print("\nvehicle type involved most")
cur.execute("""
select vehicle_category,
sum(accident_count) as Total_Accident
from traffic_dataset
where accident_count >0
group by vehicle_category
order by Total_Accident desc;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result8_2= pd.DataFrame(rows, columns=cols)
print(result8_2)


# Q9:How are accidents split by severity (damage only, minor, serious, fatal), and which weather and area has the most serious and fatal cases?
# accidents split by severity
print("\naccidents split by severity")
cur.execute("""
select accident_severity, sum(accident_count) as Total_Accident
from traffic_dataset
where  accident_count >0
group by accident_severity
order by Total_Accident desc ;
""")
rows= cur.fetchall()
cols = [c[0] for c in cur.description]     
result9_1= pd.DataFrame(rows, columns=cols)
print(result9_1)

#  weather and area with most serious and fatal cases?
print("\nweather and area with most serious and fatal cases?")
cur.execute("""
select area , weather_condition,
sum(serious_injuries + fatalities) as Serious_and_Fatal
from traffic_dataset
group by area ,weather_condition
order by Serious_and_Fatal desc;
""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result9_2= pd.DataFrame(rows, columns=cols)
print(result9_2)


# Which Top 5 roads have both high traffic volume and high accidents
print("\nWhich Top 5 roads have both high traffic volume and high accidents")
cur.execute("""
SELECT road,
       ROUND(AVG(traffic_volume), 0) AS avg_traffic_volume,
       SUM(accident_count)           AS total_accidents
FROM traffic_dataset
GROUP BY road
HAVING AVG(traffic_volume) > (SELECT AVG(traffic_volume) FROM traffic_dataset)
ORDER BY total_accidents DESC
LIMIT 5;""")
rows = cur.fetchall()
cols = [c[0] for c in cur.description]     
result10= pd.DataFrame(rows, columns=cols)
print(result10)
