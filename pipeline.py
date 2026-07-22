"""
pipeline.py — Module 2 Project Starter
Your job: implement each method in the DataPipeline class below.
The docstrings describe exactly what each method should do.
"""
import os
import re

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

class DataPipeline:
    """
    A data processing pipeline for employee survey data.

    Usage (once implemented):
        pipeline = DataPipeline("data/messy_employee_survey.csv")
        results = pipeline.run()
    """

    # Canonical spellings for normalization — use these dicts in your clean() method.
    DEPT_MAP = {
        "engineering": "Engineering",
        "eng":         "Engineering",
        "marketing":   "Marketing",
        "mktg":        "Marketing",
        "sales":       "Sales",
        "hr":          "HR",
        "human resources": "HR",
        "h.r.":        "HR",
        "finance":     "Finance",
        "fin":         "Finance",
    }

    LOC_MAP = {
        "new york":        "New York",
        "nyc":             "New York",
        "chicago":         "Chicago",
        "chi":             "Chicago",
        "austin":          "Austin",
        "austin, tx":      "Austin",
        "atx":             "Austin",
        "seattle":         "Seattle",
        "sea":             "Seattle",
        "remote":          "Remote",
        "work from home":  "Remote",
    }

    # This stores the file path                                                            
    def __init__(self, filepath):                                                      # "The _init_ loads the CSV" 
        """Load the CSV at `filepath` into self.df (a pandas DataFrame).
        Print how many rows and columns were loaded.

        Hint: use pd.read_csv()
        Wrap the load in try/except to catch FileNotFoundError.

        Args:
            filepath: path to the messy CSV file
        """

        #This creates the DataFrame variables                                                           
        self.filepath = filepath                                              
        self.df = None
        self.raw_df = None
        # Here we load the csv file into the DataFrame                                                           
        self.df = pd.read_csv(filepath)                                       
        try:
            self.raw_df = self.df.copy()

            rows, columns = self.df.shape

            print("CSV loaded successfully.")
            print(f"Loaded {rows} rows and {columns} columns.")

        except FileNotFoundError:
            print(f"File not found: {filepath}")

        except pd.errors.EmptyDataError:
            print("The CSV file is empty.")

        except pd.errors.ParserError:
            print("The CSV file could not be parsed.")

        except Exception as error:
            print(f"An unexpected error occurred: {error}")

    def clean(self):                                                                     # "The clean() cleans and also standardiezes the data"
        """Clean the DataFrame stored in self.df and print a summary.

        Steps to implement (in order):
        1. Remove rows with duplicate employee_id (keep first occurrence).
           Hint: df.drop_duplicates(subset=["employee_id"], keep="first")

        2. Standardize 'name' — strip whitespace, title case.
           Hint: df["name"].str.strip().str.title()

        3. Normalize 'department' — map messy variants to canonical names.
           Hint: df["department"].str.strip().str.lower().map(self.DEPT_MAP)

        4. Normalize 'office_location' — same pattern as department.
           Hint: use self.LOC_MAP

        5. Convert 'salary' to float — strip "$" and "," first, set negatives to None.
           Hint: write a helper function and use df["salary"].apply(helper)
                 import re; re.sub(r"[$,]", "", str(val)) strips the symbols

        6. Convert 'years_experience' to numeric; set values > 50 to None (outliers).
           Hint: pd.to_numeric(..., errors="coerce")

        7. Convert 'satisfaction_score' to numeric; set values outside 1–10 to None.

        8. Parse 'survey_date' — multiple formats exist (MM/DD/YYYY, YYYY-MM-DD, DD-MM-YYYY).
           Hint: write a helper that tries pd.to_datetime(val, format=fmt) for each format.
                 Formats to try: "%m/%d/%Y", "%Y-%m-%d", "%d-%m-%Y"

        After all steps, reassign self.df = df and print a missing-values summary.

        Returns self so calls can be chained: pipeline.clean().analyze()
        """

        # Creates a copy so the original data is not modified
        if self.df is None:                                           
            print("No data is available to clean.")
            return self

        df = self.df.copy()
                                                                     
        original_rows = len(df)                                        
        # Removes duplicate employee IDs
        df = df.drop_duplicates(                                       
            subset=["employee_id"],
            keep="first"
        )

        duplicates_removed = original_rows - len(df)

        # Step 2: Clean the name column
        # Standardizes employee names
        df["name"] = df["name"].str.strip().str.title()                

        self.df = df

        # Step 3: Normalize the department column
        # Normalizes department names
        df["department"] = (                                            
            
            df["department"]
            .str.strip()
            .str.lower()
            .map(self.DEPT_MAP)
        )

        # Step 4: Normalize the office location column
        # Normalizes office locations
        df["office_location"] = (                                       
            df["office_location"]
            .str.strip()
            .str.lower()
            .map(self.LOC_MAP)
        )

        # Step 5: Convert salary to numeric
        # Helpers function to clean salary values   
        def clean_salary(value):                                        
            try:
                cleaned_value = re.sub(r"[$,]", "", str(value))
                salary = float(cleaned_value)

                if salary < 0:
                    return None

                return salary

            except (ValueError, TypeError):
                return None

        df["salary"] = df["salary"].apply(clean_salary)

        # Step 6: Convert years of experience to numeric
        # Converts years of experience to numeric values
        df["years_experience"] = pd.to_numeric(                           
            df["years_experience"],
            errors="coerce"
        )

        df.loc[
            df["years_experience"] > 50,
            "years_experience"
        ] = None

        # Step 7: Convert satisfaction score to numeric
        # Converts satisfaction scores to numeric values
        df["satisfaction_score"] = pd.to_numeric(                         
            df["satisfaction_score"],
            errors="coerce"
        )

        df.loc[
            (df["satisfaction_score"] < 1)
            | (df["satisfaction_score"] > 10),
            "satisfaction_score"
        ] = None

        # Step 8: Convert survey dates to datetime
        # Helper function to convert survey dates
        def parse_date(value):                                            
            formats = [
                "%m/%d/%Y",
                "%Y-%m-%d",
                "%d-%m-%Y"
            ]

            for date_format in formats:
                try:
                    return pd.to_datetime(value, format=date_format)
                except (ValueError, TypeError):
                    continue

            return pd.NaT

        df["survey_date"] = df["survey_date"].apply(parse_date)

        # Step 9: Handle missing values
        missing_before = df.isnull().sum().sum()

        salary_median = df["salary"].median()
        experience_median = df["years_experience"].median()
        satisfaction_median = df["satisfaction_score"].median()

        df["salary"] = df["salary"].fillna(salary_median)

        df["years_experience"] = df["years_experience"].fillna(
            experience_median
        )

        df["satisfaction_score"] = df["satisfaction_score"].fillna(
            satisfaction_median
        )

        df["comments"] = df["comments"].fillna("No comment provided")

        missing_after = df.isnull().sum().sum()
        missing_fixed = missing_before - missing_after

        # Displays the cleaning summary
        print("\n=== Cleaning Summary ===")                               
        print(f"Removed {duplicates_removed} duplicate employee IDs.")
        print(f"Fixed {missing_fixed} missing values.")

        print("\n=== Missing Values After Cleaning ===")
        print(df.isnull().sum())

        self.df = df

        return self

    def analyze(self):                                                                    # "The analyze() calculates statistics 
        """Compute summary statistics from the cleaned self.df.

        Compute and print:
        1. Average salary by department
           Hint: df.groupby("department")["salary"].mean().round(0)

        2. Average satisfaction score by department

        3. Headcount by office location
           Hint: df["office_location"].value_counts()

        4. Pearson correlation between years_experience and salary
           Hint: drop rows where either is NaN, then Series.corr()

        5. One additional insight of your choice (e.g., satisfaction by location)

        Return a dict with all results so main.py can use them.
        Keys to use: "avg_salary_by_dept", "avg_satisfaction_by_dept",
                     "headcount_by_location", "experience_salary_correlation",
                     "avg_satisfaction_by_location"
        """
        if self.df is None:
            print("No data is available to analyze.")
            return {}
        
        # Calculates average salary by department
        avg_salary_by_dept = (
            self.df.groupby("department")["salary"]                    
            .mean()
            .round(0)
        )
        # Calculates average satisfaction by department
        avg_satisfaction_by_dept = (
            self.df.groupby("department")["satisfaction_score"]        
            .mean()
            .round(2)
        )
        
        headcount_by_location = (
            self.df["office_location"]                                
        )
        # Removes rows with missing values before calculating correltaion 
        correlation_data = self.df[                                   
            ["years_experience", "salary"]                           
        ].dropna()
        
        # Calculates the correlation between experience and salary
        experience_salary_correlation = (                              
            correlation_data["years_experience"]
            .corr(correlation_data["salary"])
        )

         # Calculates average satisfaction by office location
        avg_satisfaction_by_location = (                                     
            self.df.groupby("office_location")["satisfaction_score"]
            .mean()
            .round(2)
        )

        results = {
            "avg_salary_by_dept": avg_salary_by_dept,                       
            "avg_satisfaction_by_dept": avg_satisfaction_by_dept,
            "headcount_by_location": headcount_by_location,
            "experience_salary_correlation": round(
                experience_salary_correlation,
                3
            ),
            "avg_satisfaction_by_location": avg_satisfaction_by_location
        }

        # Displays the analysis results
        print("\n=== Analysis Results ===")                            

        for key, value in results.items():
            print(f"\n{key}:")
            print(value)

        return results

    def visualize(self, output_path="output/charts.png"):                                   # "The vizualize() creates the charts"
        """Create and save visualizations to `output_path`.

        Required charts:
        - Bar chart: average salary by department
        - Histogram: satisfaction score distribution (bins 1–10)
        Bonus:
        - Horizontal bar: headcount by office location

        Use matplotlib with plt.subplots() for a multi-chart layout.
        Save with plt.savefig(output_path, dpi=120, bbox_inches="tight").
        Call plt.close() after saving.

        Hint: import matplotlib; matplotlib.use("Agg") at top of file
              prevents errors when no display is available.

        Args:
            output_path: where to save the PNG file
        """
        if self.df is None:
            print("No data is available to visualize.")
            return
        
        # Prepares the data for the charts
        avg_salary = (                                             
            self.df.groupby("department")["salary"]
            .mean()
        )

        satisfaction = self.df["satisfaction_score"]

        # Creates a figure with two charts
        fig, axes = plt.subplots(                                  
            1,
            2,
            figsize=(12, 5)
        )
        # Createss the average salary bar chart
        avg_salary.plot(                                           
            kind="bar",
            ax=axes[0]
        )

        axes[0].set_title("Average Salary by Department")
        axes[0].set_xlabel("Department")
        axes[0].set_ylabel("Average Salary")
        # Creates the satisfaction score histogram
        axes[1].hist(                                         
            satisfaction,
            bins=10
        )

        axes[1].set_title("Satisfaction Score Distribution")
        axes[1].set_xlabel("Satisfaction Score")
        axes[1].set_ylabel("Number of Employees")

        # Saves the charts to the output folder
        plt.tight_layout()    

        # Creates the output folder if it doesn't exist
        os.makedirs(                                          
            os.path.dirname(output_path),
            exist_ok=True
        )

        plt.savefig(
            output_path,
            dpi=120,
            bbox_inches="tight"
        )

        plt.close()

        print(f"Charts saved to: {output_path}")

    def export(self, output_path="output/clean_employees.csv"):                                # "The export() saves the clean data"
        """Save the cleaned self.df to a CSV at `output_path`.

        Create the output directory if it doesn't exist.
        Wrap in try/except.

        Hint: df.to_csv(output_path, index=False)

        Args:
            output_path: path for the exported CSV
        """

        if self.df is None:                                                 
            print("No data is available to export.")
            return

        os.makedirs(
            os.path.dirname(output_path),
            exist_ok=True
        )

        # Exports the cleaned data to a CSV file
        try:
            self.df.to_csv(                                         
                output_path,
                index=False
            )

            print(f"Cleaned data exported to: {output_path}")

        except Exception as error:
            print(f"Error exporting data: {error}")

    def run(self):                                                                             # "The run, runs every step in the correct order"
        """Execute the full pipeline: clean → analyze → visualize → export.

        Build output paths using os.path.join(os.path.dirname(__file__), "output", ...).
        Return the results dict from analyze().
        """

        # Builds the output file paths
        base_dir = os.path.dirname(__file__)                          
        charts_path = os.path.join(
            base_dir,
            "output",
            "charts.png"
        )

        export_path = os.path.join(
            base_dir,
            "output",
            "clean_employees.csv"
        )

        # Runs the complete data processing pipeline
        self.clean()                                                   
        results = self.analyze()
        self.visualize(charts_path)
        self.export(export_path)

        # Returns the analysis results
        return results                                                 
    


# Employee Survey Data Pipeline
# ============================================================
# CSV loaded successfully.
# Loaded 200 rows and 9 columns.

# === Cleaning Summary ===
# Removed 10 duplicate employee IDs.
# Fixed 94 missing values.

# === Missing Values After Cleaning ===
# employee_id           0
# name                  0
# department            0
# office_location       0
# salary                0
# years_experience      0
# satisfaction_score    0
# survey_date           0
# comments              0
# dtype: int64

# === Analysis Results ===

# avg_salary_by_dept:
# department
# Engineering     97817.0
# Finance         89347.0
# HR             102407.0
# Marketing      102084.0
# Sales           99839.0
# Name: salary, dtype: float64

# avg_satisfaction_by_dept:
# department
# Engineering    5.63
# Finance        5.49
# HR             5.80
# Marketing      6.18
# Sales          5.08
# Name: satisfaction_score, dtype: float64

# headcount_by_location:
# 0      New York
# 1       Seattle
# 2       Seattle
# 3      New York
# 4       Chicago
  #        ...   
# 195      Austin
# 196     Chicago
# 197     Seattle
# 198      Austin
# 199      Remote
# Name: office_location, Length: 190, dtype: str

# experience_salary_correlation:
# 0.024

# avg_satisfaction_by_location:
# office_location
# Austin      5.88
# Chicago     6.00
# New York    5.56
# Remote      4.92
# Seattle     6.02
# Name: satisfaction_score, dtype: float64
# Charts saved to: C:\C Drive Coding Temple C drive\Moduel 2\module-02-advanced-python\output\charts.png
# Cleaned data exported to: C:\C Drive Coding Temple C drive\Moduel 2\module-02-advanced-python\output\clean_employees.csv
