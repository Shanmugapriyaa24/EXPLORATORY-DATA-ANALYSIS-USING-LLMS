import logging

from groq import Groq

from config import Config
from utils import DataProcessor

# Initialize Groq client
client = Groq(api_key=Config.GROQ_API_KEY) if Config.GROQ_API_KEY else None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_llm(prompt, df=None, system_prompt="You are a helpful AI assistant."):
    """Send prompt + dataset context to Groq (if configured)"""
    try:
        if client is None:
            ctx = DataProcessor.df_context(df) if df is not None else ""
            return f"(LLM unavailable) Prompt: {prompt}\n\nData preview:\n{ctx}"

        context = DataProcessor.df_context(df) if df is not None else ""
        full_prompt = f"{context}\n\n{prompt}" if context else prompt

        response = client.chat.completions.create(
            model=Config.MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": full_prompt},
            ],
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error in run_llm: {str(e)}")
        return f"❌ Error: {str(e)}"

# ------------------- AGENTS -------------------

class ChatAgent:
    def __init__(self):
        self.system_prompt = """
        You are a helpful AI assistant.
        - Keep answers concise.
        - If a dataset is uploaded, always use it in context.
        - Always use Markdown formatting (## headings, tables, lists).
        """

    def chat(self, prompt, df=None):
        return run_llm(prompt, df, self.system_prompt)

class DataAnalysisAgent:
    def __init__(self):
        self.system_prompt = """
        You are an expert data analyst.
        Always structure analysis in Markdown:

        ## 📊 Data Analysis
        - **Missing values**
        - **Duplicates**
        - **Summary statistics**

        ## 📋 Statistics
        | Column | Mean | Median | Min | Max |

        ## 💡 Key Observations
        - Short bullet insights
        """

    def analyze(self, df, prompt):
        if df is None:
            return "📋 No data available. Please upload a dataset."
        return run_llm(prompt, df, self.system_prompt)

class EDAAgent:
    def __init__(self):
        self.system_prompt = """
        You are an EDA specialist.
        Format answers in Markdown:

        ## 🔍 Overview
        Short paragraph summary

        ## 📊 Results
        - Tables (Markdown) or suggested charts

        ## 💡 Insights
        - 2–3 bullet points with key findings
        """

    def eda(self, df, prompt):
        if df is None:
            return "📊 No data available. Please upload a dataset."
        return run_llm(prompt, df, self.system_prompt)

class SQLAgent:
    def __init__(self):
        self.system_prompt = """
        You are a SQL expert.
        Output query + result in Markdown tables.
        """

    def sql(self, df, prompt):
        if df is None:
            return "💾 No data available. Please upload a dataset."
        return run_llm(prompt, df, self.system_prompt)

class VizAgent:
    def __init__(self):
        self.system_prompt = """
        You are a data visualization expert.
        The backend will render charts. You only explain what they mean.
        """

    def viz(self, df, prompt):
        if df is None:
            return {"response": "📈 No data available. Please upload a dataset."}

        chart_path = None
        try:
            if "distribution" in prompt.lower():
                plt.figure(figsize=(6,4))
                for col in df.select_dtypes(include="number").columns:
                    sns.histplot(df[col], kde=True, label=col, alpha=0.5)
                plt.legend()
                plt.title("Distribution of Numeric Columns")
                chart_path = self._save_chart()

            elif "correlation" in prompt.lower():
                plt.figure(figsize=(6,4))
                sns.heatmap(df.corr(), annot=True, cmap="coolwarm")
                plt.title("Correlation Heatmap")
                chart_path = self._save_chart()

            elif "boxplot" in prompt.lower():
                plt.figure(figsize=(6,4))
                sns.boxplot(data=df.select_dtypes(include="number"))
                plt.title("Boxplot of Numeric Columns")
                chart_path = self._save_chart()

            elif "trend" in prompt.lower() and any("time" in c.lower() for c in df.columns):
                time_col = [c for c in df.columns if "time" in c.lower()][0]
                num_col = df.select_dtypes(include="number").columns[0]
                plt.figure(figsize=(6,4))
                plt.plot(df[time_col], df[num_col])
                plt.title(f"Trend of {num_col} over {time_col}")
                chart_path = self._save_chart()

            if chart_path:
                return {
                    "response": f"## 📈 Visualization\n\n![Chart]({chart_path})\n\n## 💡 Interpretation\n- This chart provides insights into your dataset.",
                    "is_chart": True
                }

        except Exception as e:
            return {"response": f"❌ Chart generation failed: {str(e)}"}

        return {"response": run_llm(prompt, df, self.system_prompt)}

    def _save_chart(self):
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight")
        buf.seek(0)
        img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
        buf.close()
        plt.close()
        return f"data:image/png;base64,{img_b64}"

class InsightsAgent:
    def __init__(self):
        self.system_prompt = """
        You are a business insights expert.
        Extract exactly 7 insights. Use Markdown numbering + short explanations.
        """

    def insights(self, df):
        if df is None:
            return "💡 No data available. Please upload a dataset."
        prompt = "Analyze this dataset and provide exactly 7 structured business insights."
        return run_llm(prompt, df, self.system_prompt)        