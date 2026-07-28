# Databricks notebook source
# MAGIC %md
# MAGIC
# MAGIC <div style="text-align: center; line-height: 0; padding-top: 9px;">
# MAGIC   <img
# MAGIC     src="https://databricks.com/wp-content/uploads/2018/03/db-academy-rgb-1200px.png"
# MAGIC     alt="Databricks Learning"
# MAGIC   >
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC # Experimentation with Databricks Genie Code
# MAGIC
# MAGIC In this demo, we will explore how **Databricks Genie Code** can help automate common data science workflows in Databricks, including data exploration, feature preparation, model training, evaluation, and **MLflow** tracking.
# MAGIC
# MAGIC Unlike AutoML, which automatically trains and selects models using a predefined workflow, **Genie Code allows you to guide the workflow using natural language prompts**, while still keeping full transparency into the code that is generated and executed.
# MAGIC
# MAGIC ## Learning Objectives
# MAGIC
# MAGIC By the end of this lesson, you will be able to:
# MAGIC
# MAGIC 1. **Use Databricks Genie Code to build ML workflows**
# MAGIC    - Generate code for an end-to-end experimentation workflow using natural language prompts
# MAGIC    - Execute multi-step tasks such as EDA, training, evaluation, and tracking
# MAGIC
# MAGIC 2. **Train baseline models for different prediction tasks**
# MAGIC    - Classification: predict whether a wine is high quality
# MAGIC    - Regression: predict the wine quality score
# MAGIC
# MAGIC 3. **Track and compare results using MLflow Experiments**
# MAGIC    - View metrics, parameters, and artifacts in the Experiments UI
# MAGIC    - Identify a baseline "champion" model based on evaluation metrics
# MAGIC
# MAGIC 4. **Register the best model to Unity Catalog**
# MAGIC    - Register trained models to Unity Catalog for governance and future deployment

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## REQUIRED - SELECT A COMPUTE ENVIRONMENT
# MAGIC
# MAGIC <div style="border-left: 4px solid #F44336; background: #FFEBEE; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC <div>
# MAGIC <strong style="color: #C62828; font-size: 1.1em;">Select Compute</strong>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;">Before starting this notebook, select the required compute environment listed below.</p>
# MAGIC <ul style="margin: 12px 0 0 16px; color: #333;">
# MAGIC <li><strong>Serverless Compute, Version 5</strong> — How to select an environment version: <a href="https://docs.databricks.com/aws/en/compute/serverless/dependencies#-select-an-environment-version" style="color: #1976D2; text-decoration: underline;">AWS</a> | <a href="https://learn.microsoft.com/azure/databricks/compute/serverless/dependencies#select-an-environment-version" style="color: #1976D2; text-decoration: underline;">Azure</a> | <a href="https://docs.databricks.com/gcp/en/compute/serverless/dependencies#-select-an-environment-version" style="color: #1976D2; text-decoration: underline;">GCP</a></li>
# MAGIC </ul>
# MAGIC <p style="margin: 8px 0 0 0; color: #333;"><strong>NOTE:</strong> This notebook was <strong>developed and tested using Serverless V5</strong>. Other compute options may work but are not guaranteed to behave the same or support all features demonstrated.</p>
# MAGIC </div>
# MAGIC </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC **Important:** Genie Code can generate and execute code in your notebook (with your permission). While it has guardrails to prevent dangerous actions, you should only use it with code and data you trust.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Classroom Setup
# MAGIC
# MAGIC Run the following cell to configure the environment for this lesson.

# COMMAND ----------

# MAGIC %run ../Includes/Classroom-Setup-Agent_mode

# COMMAND ----------

print(f"Username:          {DA.username}")
print(f"Catalog Name:      {DA.catalog_name}")
print(f"Schema Name:       {DA.schema_name}")
print(f"Working Directory: {DA.paths.working_dir}")
print(f"Datasets Location: {DA.paths.datasets}")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Understanding Databricks Genie Code 
# MAGIC
# MAGIC Databricks Genie Code is an AI-powered assistant embedded into the Databricks workspace. It can help you write code, understand data, debug errors, and explain results.
# MAGIC
# MAGIC **Genie Code** is an agent that can perform multi-step data science tasks such as:
# MAGIC
# MAGIC - Understanding the dataset and generating an approach
# MAGIC - Building features for ML workflows
# MAGIC - Training one or more models
# MAGIC - Evaluating models using common metrics
# MAGIC - Logging runs and artifacts to **MLflow**
# MAGIC - Helping identify a baseline "champion" model
# MAGIC
# MAGIC Genie Code is especially useful when you want an AutoML-like experience, but with:
# MAGIC - **More control** over the workflow
# MAGIC - **More transparency** into the generated code
# MAGIC - The ability to customize the workflow using natural language

# COMMAND ----------

# MAGIC %md
# MAGIC ### How to Access Genie Code
# MAGIC
# MAGIC To use Genie Code in Databricks:
# MAGIC
# MAGIC 1. Open the **Genie Code** panel on the right side of the notebook.  
# MAGIC ![AutoML Create Experiment](../Includes/images/03_Genie_code_intro.png)
# MAGIC 2. Use prompts like:
# MAGIC    - "Analyze the dataset and suggest features"
# MAGIC    - "Train baseline classification models and log to MLflow"
# MAGIC    - "Pick the best run based on F1-score"
# MAGIC
# MAGIC Genie Code generates executable code directly in the notebook context, which you can run, inspect, and modify.

# COMMAND ----------

# MAGIC %md
# MAGIC ### Best Practices for Genie Code Prompts
# MAGIC
# MAGIC To get reliable and repeatable results from Genie Code, write prompts that clearly specify:
# MAGIC
# MAGIC - **Dataset name**
# MAGIC - **Target column**
# MAGIC - **Task type** (classification or regression)
# MAGIC - **Columns to exclude** (such as identifiers)
# MAGIC - **Train/test split instructions**
# MAGIC - **Evaluation metrics**
# MAGIC - **Where to log results** (MLflow experiment name)
# MAGIC
# MAGIC **Example:**
# MAGIC > "Train a classification model using `wine_quality_table`. Create label `is_high_quality`.  
# MAGIC > Exclude `wine_id`. Split train/test with seed 42.  
# MAGIC > Evaluate using F1-score and ROC-AUC. Log runs to MLflow."

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Important Considerations
# MAGIC
# MAGIC <div style="border-left: 4px solid #f57c00; background: #fff3e0; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC     <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC         <span style="font-size: 24px;">⚠️</span>
# MAGIC         <div>
# MAGIC             <strong style="color: #e65100; font-size: 1.1em;">Always Review Generated Code</strong>
# MAGIC             <p style="margin: 8px 0 0 0; color: #333;">
# MAGIC                 Genie Code can accelerate development, but you remain responsible for reviewing the generated code and verifying correctness before running it.
# MAGIC             </p>
# MAGIC         </div>
# MAGIC     </div>
# MAGIC </div>
# MAGIC
# MAGIC <div style="border-left: 4px solid #1976d2; background: #e3f2fd; padding: 16px 20px; border-radius: 4px; margin: 16px 0;">
# MAGIC     <div style="display: flex; align-items: flex-start; gap: 12px;">
# MAGIC         <span style="font-size: 24px;">🛠️</span>
# MAGIC         <div>
# MAGIC             <strong style="color: #0d47a1; font-size: 1.1em;">Troubleshooting Genie Code Panel</strong>
# MAGIC             <p style="margin: 8px 0 0 0; color: #333;">
# MAGIC                 If you do not see the Genie Code panel, try the following:
# MAGIC             </p>
# MAGIC             <ul style="margin: 8px 0 0 18px; color: #333;">
# MAGIC                 <li>Confirm you are using a supported Databricks Runtime version</li>
# MAGIC                 <li>Ensure Databricks Genie Code is enabled in your workspace</li>
# MAGIC                 <li>Refresh your browser or reopen the notebook</li>
# MAGIC             </ul>
# MAGIC             <p style="margin: 10px 0 0 0; color: #333;">
# MAGIC                 <strong>Note:</strong> Your instructor may have already configured the required workspace settings for this course.
# MAGIC             </p>
# MAGIC         </div>
# MAGIC     </div>
# MAGIC </div>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Comprehensive Exploratory Data Analysis
# MAGIC
# MAGIC Genie Code can perform sophisticated EDA tasks through natural language instructions. This section guides you through comprehensive data exploration.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Statistical Analysis and Data Profiling
# MAGIC
# MAGIC Use Genie Code to generate comprehensive statistical summaries and identify data quality issues.
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Perform comprehensive EDA on @wine_quality_table. I want to understand column statistics, data distributions, missing values, and potential data quality issues. Think like a data scientist and provide insights.
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>
# MAGIC
# MAGIC 3. Genie Code will propose one or more code blocks to run.  
# MAGIC    - When prompted, click **Allow** to let Genie Code execute the code.
# MAGIC
# MAGIC    - You may see the approval buttons like **Allow** / **Decline** (as shown in the screenshot).
# MAGIC    ![Genie Code Create Experiment](../Includes/images/03_running_cell.png)
# MAGIC    - If you see the dropdown that says **Ask every time**, you can keep it as-is (recommended for learners), or change it based on your preference.
# MAGIC 4. Review the generated code in the notebook cells and run/modify it if needed.
# MAGIC
# MAGIC **Note:** The suggested code will print its output in the next cell after this one.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Data Visualization and Pattern Discovery
# MAGIC
# MAGIC Leverage Genie Code's visualization capabilities to uncover patterns and relationships in your data.
# MAGIC
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Generate correlation analysis and heatmaps to identify relationships between numeric columns.
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Machine Learning Model Development
# MAGIC
# MAGIC Now we'll use Genie Code to build and evaluate machine learning models based on our exploratory analysis.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Data Preparation and Feature Engineering
# MAGIC
# MAGIC Use Genie Code to prepare your data for machine learning, including feature engineering and data preprocessing.
# MAGIC
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Identify which features most influence wine quality, guiding process improvements and ingredient selection.
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>
# MAGIC

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Train multiple machine learning models on our prepared dataset to predict wine quality using the most important features. Compare different algorithms (e.g., Random Forest, Gradient Boosting, Linear models) and evaluate them using appropriate metrics. Show me model performance comparisons and feature importance.
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Model Optimization and Hyperparameter Tuning
# MAGIC
# MAGIC Please note: The code that Genie Code produces may take more than 10 minutes to execute. If you do not have time to accomplish this, please skip this part of the demo.
# MAGIC
# MAGIC Use Genie Code to optimize your best-performing model through hyperparameter tuning.
# MAGIC
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Perform hyperparameter tuning on the best-performing model from our comparison. Use techniques like grid search or random search to optimize model performance. Show me the improvement in metrics after tuning.
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ## Make an MLflow Run and Register the Model in Unity Catalog
# MAGIC
# MAGIC In this section, we will register our best model to **Unity Catalog**.
# MAGIC
# MAGIC ### Why register models?
# MAGIC
# MAGIC Registering models in Unity Catalog provides:
# MAGIC
# MAGIC - Centralized governance and discoverability
# MAGIC - Access control and auditing
# MAGIC - A versioned, reusable model artifact (`ModelName` + `Version`)
# MAGIC - A clear path to deployment using **Model Serving**
# MAGIC
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Please run the best model using MLflow and register the model in Unity Catalog using the current default catalog and schema. Name the model "genie_model". Then, set the alias of this model to "genie-generated".
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>

# COMMAND ----------

# MAGIC %md
# MAGIC ### 6.6. Verify in the Databricks UI
# MAGIC
# MAGIC To confirm that your model was successfully registered in Unity Catalog:
# MAGIC
# MAGIC 1. In the left sidebar, click **Catalog**.
# MAGIC 2. Open the catalog and schema created during classroom setup.
# MAGIC 3. Select the **Models** tab.
# MAGIC
# MAGIC The model is now ready for deployment using **Databricks Model Serving**, which we will talk about shortly.

# COMMAND ----------

# MAGIC %md
# MAGIC ## Model Interpretation and Business Insights
# MAGIC
# MAGIC The final step involves interpreting your machine learning results and extracting actionable business insights.

# COMMAND ----------

# MAGIC %md-sandbox
# MAGIC ### Business Recommendations and Next Steps
# MAGIC
# MAGIC Use the same process as above to execute the next prompt:
# MAGIC
# MAGIC 1. Select this cell to ensure any code cells Genie Code generates will be placed immediately below this cell.
# MAGIC
# MAGIC 2. Copy and paste the prompt below into Genie Code's input box.
# MAGIC
# MAGIC - **Prompt:**
# MAGIC
# MAGIC <button onclick="copyBlock()" style="background:#ff6b3d; color:white; border:none; padding:8px 14px; border-radius:6px; cursor:pointer; font-weight:600;">
# MAGIC Copy Prompt
# MAGIC </button>
# MAGIC
# MAGIC <pre id="copy-block" style="font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace; border:1px solid #e5e7eb; border-radius:10px; background:#f8fafc; padding:14px 16px; font-size:0.85rem; line-height:1.35; white-space:pre;">
# MAGIC <code>
# MAGIC Based on our EDA and machine learning results, provide business recommendations and actionable insights. What should stakeholders know about the patterns we discovered? What are the next steps for deploying or improving this model?
# MAGIC
# MAGIC Place any generated cells immediately below the currently selected cell.
# MAGIC </code></pre>
# MAGIC
# MAGIC <script>
# MAGIC function copyBlock() {
# MAGIC   const el = document.getElementById("copy-block");
# MAGIC   if (!el) return;
# MAGIC   const text = el.innerText;
# MAGIC
# MAGIC   if (navigator.clipboard && navigator.clipboard.writeText) {
# MAGIC     navigator.clipboard.writeText(text)
# MAGIC       .then(() => alert("Agent prompt copied!"))
# MAGIC       .catch(err => fallbackCopy(text));
# MAGIC   } else {
# MAGIC     fallbackCopy(text);
# MAGIC   }
# MAGIC }
# MAGIC
# MAGIC function fallbackCopy(text) {
# MAGIC   const textarea = document.createElement("textarea");
# MAGIC   textarea.value = text;
# MAGIC   textarea.style.position = "fixed";
# MAGIC   textarea.style.left = "-9999px";
# MAGIC   document.body.appendChild(textarea);
# MAGIC   textarea.select();
# MAGIC   try {
# MAGIC     document.execCommand("copy");
# MAGIC     alert("Agent prompt copied!");
# MAGIC   } catch (err) {
# MAGIC     alert("Could not copy automatically. Please copy manually.");
# MAGIC   } finally {
# MAGIC     document.body.removeChild(textarea);
# MAGIC   }
# MAGIC }
# MAGIC </script>

# COMMAND ----------

# MAGIC %md
# MAGIC ## Conclusion
# MAGIC
# MAGIC In this demo, you learned how to use **Databricks Genie Code** to accelerate common data science workflows in Databricks.
# MAGIC
# MAGIC ### Key Takeaways
# MAGIC
# MAGIC - **Genie Code** provides an AutoML-like experience with more control and transparency
# MAGIC - You can use natural language prompts to generate end-to-end ML workflows
# MAGIC - Genie Code integrates seamlessly with **MLflow** for experiment tracking
# MAGIC - Trained models can be registered in **Unity Catalog** for governance and deployment
# MAGIC
# MAGIC ### What You Accomplished
# MAGIC
# MAGIC By completing this demo, you were able to:
# MAGIC
# MAGIC 1. Use Genie Code prompts to generate ML workflows
# MAGIC 2. Register champion models to Unity Catalog

# COMMAND ----------

# MAGIC %md
# MAGIC ## Next Steps
# MAGIC
# MAGIC In the next lesson, you will explore **Databricks Model Serving** and learn how to deploy registered models for real-time inference using serving endpoints.
# MAGIC
# MAGIC This will allow you to serve models trained in this course, whether built manually or generated using Genie Code.

# COMMAND ----------

# MAGIC %md
# MAGIC &copy; 2026 Databricks, Inc. All rights reserved. Apache, Apache Spark, Spark, the Spark Logo, Apache Iceberg, Iceberg, and the Apache Iceberg logo are trademarks of the <a href="https://www.apache.org/" target="_blank">Apache Software Foundation</a>.<br/><br/><a href="https://databricks.com/privacy-policy" target="_blank">Privacy Policy</a> | <a href="https://databricks.com/terms-of-use" target="_blank">Terms of Use</a> | <a href="https://help.databricks.com/" target="_blank">Support</a>
# MAGIC