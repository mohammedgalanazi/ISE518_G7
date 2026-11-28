# ISE 518 Course Project Guidelines (as provided by the instructor)

Verbatim copy, kept for reference. The notebook plan in notebook_plan.md maps every step below to a notebook section.

Guidelines:

    Projects MUST be done in a group of 3 students.
    Students explore the applicability of the different techniques studied in the course to handle a selected reliability/maintenance problem.
    Students choose a data analytics approach to handle this problem and justify their choice.
    Students establish a set of evaluation metrics and analyze experimentally the performance of the implemented technique in Python with different parameters. Students must identify the pros and cons of the implemented approach and how this solution differs or extends the related approaches reported in the recent literature.
    Students conduct a comparative study between the selected approach and other potential approach to quantitatively and qualitatively evaluate these approaches in terms of a number of well-defined evaluation metrics and using the problem data as a benchmark dataset.

Suggested Project Ideas:

The following is a suggested list of problems for the course projects. Registration is on a first come, first served basis.

  Problem
	

 Description
	

 Data source

 Anomaly Detection in Wind Turbine Maintenance 
	

Detect anomalies in wind turbine sensor data to identify potential failures early, reducing downtime in renewable energy systems.
	

 https://www.kaggle.com/datasets/berkerisen/wind-turbine-scada-dataset 

 https://zenodo.org/records/14958989 

 Predictive Maintenance for Aircraft Engines
	

Predict when aircraft engines require maintenance to prevent failures, using sensor data to forecast remaining useful life (RUL).
	

 https://www.kaggle.com/code/sharanharsoor/aircraft-predictive-maintenance 

 Failure Prediction for Rolling Bearings in Machinery
	

Predict bearing failures in rotating machinery to enable timely maintenance, using vibration sensor data.
	

 https://engineering.case.edu/bearingdatacenter

 Predictive Maintenance for Railway Systems
	

Predict maintenance needs for railway components (e.g., tracks or trains) to ensure safety and reduce service disruptions.
	

 https://www.kaggle.com/code/salmaneunus/railway-track-fault-detection-1 

 Energy Consumption Optimization in HVAC Systems
	

Optimize maintenance and operation of HVAC systems to reduce energy consumption and prevent failures, using sensor and operational data.
	

 https://www.kaggle.com/c/ashrae-energy-prediction


Project Workflow:

The following is a suggested list of problems for the course projects. Registration is on a first come, first served basis. To register, please fill in the registration form before Wednesday September 20, 2026. Please check below the registration status before selecting the project.

1. Choose Problem and Dataset

    Select a reliability or maintenance problem and a corresponding publicly available dataset from the provided list (e.g., “Predictive maintenance for aircraft engines” with the NASA CMAPSS dataset).  💡 Hint: Sample datasets related to reliability, maintenance, and data analytics are available in the [ISE 518 course GitHub repository].
    Rationale: Ensures focus on a well-defined problem with accessible data to support the application of course techniques.
    Example: Choose “Predictive maintenance for aircraft engines” using the NASA Turbofan Engine Degradation Simulation Dataset (https://ti.arc.nasa.gov/tech/dash/groups/pcoe/prognostic-data-repository/).

    Potential data sources include:

    Course GitHub repository
    Google Dataset Search
    Hugging Face Data
    Kaggle Datasets

2. Problem Characterization

    Definition: Clearly articulate the problem, including its scope and objectives. Example: Predict the remaining useful life (RUL) of aircraft engines based on sensor data to schedule maintenance and prevent failures.
    Importance: Explain why the problem matters in the context of reliability and maintenance, including its impact on industry, safety, or costs. Example: Accurate RUL prediction reduces unplanned downtime, enhances safety in aviation, and saves millions in maintenance costs.
    Challenging Aspects: Identify technical or practical challenges, such as data quality, model complexity, or real-time requirements. Example: Challenges include handling high-dimensional sensor data, dealing with noisy or missing values, and ensuring model generalizability across different engine types.
    Deliverable: A concise section in the project report (1-2 paragraphs) summarizing the problem definition, importance, and challenges.

3. Literature Review of Related Work

    Objective: Survey recent research (2020-2025) to understand existing approaches, their strengths, weaknesses, and gaps where the project can contribute.
    Tasks:
    Identify 3-5 relevant papers from sources like IEEE Xplore, ScienceDirect, or Google Scholar using keywords (e.g., “predictive maintenance,” “RUL prediction,” “anomaly detection”).
    Summarize each approach, focusing on the data analytics technique used (e.g., LSTM, random forest).
    Pros: Highlight strengths, such as high accuracy or computational efficiency. Example: LSTM models excel at capturing temporal dependencies in sensor data for RUL prediction.
    Cons: Discuss limitations, such as overfitting, high training time, or lack of interpretability. Example: LSTMs require large datasets and are computationally intensive, limiting their use in resource-constrained environments.
    Gaps for Contribution: Identify opportunities for improvement or novel contributions, such as simpler models, better interpretability, or integration with observability tools. Example: Few studies integrate LSTM predictions with real-time observability using OpenTelemetry and Grafana, which could enhance practical deployment.
    Deliverable: A literature review section in the project report (1-2 pages), including a table summarizing approaches, pros, cons, and gaps, with citations.

4. Select Primary Approach

    Choose a data analytics approach (e.g., LSTM for RUL prediction) and justify its selection based on the problem characterization and literature review.
    Rationale: The approach should address the problem’s challenges and leverage the dataset’s features while building on or addressing gaps in the literature.
    Example: Select LSTM due to its ability to model temporal dependencies in sensor data, justified by its prevalence in RUL prediction literature and suitability for time-series data.

5. Define Metrics

    Specify quantitative and qualitative evaluation metrics to assess the chosen approach and facilitate comparison with alternatives.
    Example: Quantitative: Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), R², computational time. Qualitative: Model interpretability, scalability, ease of integration with observability tools.

6. Implement in Python

    Develop the primary approach in Python, experimenting with different hyperparameters or configurations.
    Example: Use TensorFlow to implement an LSTM model for RUL prediction, testing variations like 1 vs. 2 layers or different learning rates.
    Tools: Pandas, NumPy, Scikit-learn, TensorFlow, Statsmodels, PuLP (for optimization), etc.

7. Observability Integration [Nice to have]

    Use OpenTelemetry to simulate or collect telemetry data (e.g., sensor metrics) and Grafana to create real-time monitoring dashboards for maintenance KPIs.
    Example: Configure OpenTelemetry to collect simulated engine sensor data (e.g., temperature, vibration) and visualize MTBF or anomaly alerts in Grafana.

8. Comparative Approach

    Implement a secondary approach (e.g., linear regression) for comparison, evaluating both approaches using the defined metrics.
    Example: Compare LSTM with linear regression, assessing MAE, RMSE, and interpretability, and discuss why LSTM outperforms for complex time-series but is less interpretable.

9. Experimental Analysis

    Analyze the performance of the primary approach with different parameters, using the benchmark dataset.
    Example: Test LSTM with varying layer counts and learning rates, reporting how performance (e.g., RMSE) changes.
    Identify pros (e.g., high accuracy) and cons (e.g., training time) of the approach, referencing the literature review for context.

10. Discussion and Contribution

    Summarize findings, comparing the implemented approach with literature and the secondary approach.
    Discuss how the project addresses literature gaps (e.g., integrating observability) and potential extensions (e.g., deploying the model in a real-time system).
    Example: The LSTM model with Grafana integration improves real-time monitoring compared to literature, but future work could explore lightweight models for edge devices.

11. Deliverables

    One well-commented Jupyter Notebook containing the complete project, from problem formulation to engineering recommendations.
    The notebook must read the dataset directly from a publicly accessible URL so that the analysis is reproducible without requiring students to manually download or upload the data.
    The notebook should combine Markdown and code cells and include the following sections:

    Problem Description and Characterization:  Define the real-world reliability and maintenance problem, describe the engineering context, objectives, and dataset.
    Data Exploration and Preparation: Load the data from the URL, examine data quality, visualize relevant patterns, and perform preprocessing and feature engineering as needed.
    Analytics and Modeling: Develop and implement appropriate data analytics or machine learning approaches. All code should be clearly organized and well commented, with Markdown cells explaining the rationale behind major steps and methodological choices.
    Evaluation and Results: Evaluate the proposed approach using appropriate metrics and visualizations. Discuss performance, limitations, assumptions, and relevant comparison or baseline results.
    Engineering Interpretation and Recommendations: Interpret the results in the context of reliability and maintenance, identify key findings, and provide practical engineering recommendations for decision making or maintenance planning.
    AI Use and Reflection: Briefly document how AI tools were used during the project, including where they assisted with coding, analysis, debugging, or interpretation, and explain how the student verified, modified, or rejected AI-generated outputs.

The Jupyter Notebook itself is the single final deliverable. It should be sufficiently self-contained that a reader can understand the problem, reproduce the analysis by running the notebook, evaluate the results, and understand the resulting engineering recommendations without referring to a separate report or presentation.

Example Application to a Project:

Project: Predictive Maintenance for Aircraft Engines Using the NASA C-MAPSS Dataset

Step 1: Problem and Dataset Selection: Select Remaining Useful Life (RUL) prediction for aircraft engines using the NASA C-MAPSS dataset. The dataset should be loaded directly into the Jupyter Notebook from a publicly accessible URL.

Step 2: Problem Characterization:

    Objective: Predict the RUL of aircraft engines from multivariate time-series sensor and operational data to support condition-based and predictive maintenance.
    Importance: Accurate RUL estimation can support timely maintenance decisions, reduce unplanned downtime, improve asset utilization, and enhance operational safety.
    Challenges: Multivariate time-series data, sensor noise, degradation patterns, varying operating conditions, and differences in engine lifetime.

Step 3: Data Exploration and Preparation: Explore engine operating conditions, sensor measurements, degradation trends, and RUL distributions. Identify informative and non-informative variables, perform appropriate preprocessing and normalization, and transform the sequential data into a format suitable for predictive modeling.

Step 4: Analytics and Modeling: Develop an appropriate RUL prediction model, such as an LSTM network, based on its ability to model temporal dependencies in sequential sensor data. Implement the model in Python using TensorFlow/Keras or an equivalent framework. A simpler baseline model should also be implemented to provide a meaningful performance reference.

Step 5: Evaluation and Comparative Analysis: Evaluate the models using appropriate regression metrics such as MAE, RMSE, and R². Compare the proposed approach with the baseline and analyze the trade-offs between predictive performance, computational complexity, and interpretability. Visualize predicted versus actual RUL and investigate cases where the model performs poorly.

Step 6: Engineering Interpretation and Recommendations: Interpret the results from a reliability and maintenance perspective. Discuss how the RUL predictions could support maintenance planning, identify limitations and potential risks associated with incorrect predictions, and recommend improvements or additional information required before real-world deployment.

Step 7: AI Use and Reflection: Document how generative AI tools were used during the project, for example for coding assistance, debugging, methodological suggestions, or interpretation. Students should explain how significant AI-generated outputs were verified, modified, or rejected, rather than simply reporting that AI was used.

Step 8: Optional Extension: Students seeking to extend the project may explore real-time monitoring or observability by simulating streaming sensor measurements and visualizing engine health indicators using tools such as OpenTelemetry and Grafana.

Step 9: Final Deliverable: Submit one well-commented and self-contained Jupyter Notebook integrating Markdown explanations, executable Python code, visualizations, results, evaluation, engineering interpretation, recommendations, and AI-use reflection. The notebook should retrieve the dataset directly from its URL and execute reproducibly from beginning to end.