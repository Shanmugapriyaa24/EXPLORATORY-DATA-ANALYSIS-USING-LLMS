from flask import Flask, jsonify, render_template, request

from agents import (ChatAgent, DataAnalysisAgent, EDAAgent, InsightsAgent,
                    SQLAgent, VizAgent)
from utils import DataProcessor

app = Flask(__name__)

# In-memory session state
session_state = {
    "df": None,
    "chat_history": [],
    "tool": "Chat",
    "file_name": None
}

@app.route("/")
def index():
    return render_template("index.html",
                           chat_history=session_state["chat_history"],
                           tool=session_state["tool"],
                           file_name=session_state["file_name"])

@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files.get("file")
    if file:
        try:
            df = DataProcessor.load_file(file)
            session_state["df"] = df
            session_state["file_name"] = file.filename
            msg = f"✅ File loaded: {file.filename} ({df.shape[0]} rows × {df.shape[1]} cols)"
            session_state["chat_history"].append(("system", msg))
            return jsonify({"status": "success", "message": msg})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    return jsonify({"status": "error", "message": "No file uploaded"})

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json.get("message", "")
    tool = request.json.get("tool", "Chat")
    session_state["tool"] = tool
    session_state["chat_history"].append(("user", user_msg))

    try:
        df = session_state["df"]
        if tool == "Analysis":
            resp = DataAnalysisAgent().analyze(df, user_msg)
        elif tool == "EDA":
            resp = EDAAgent().eda(df, user_msg)
        elif tool == "SQL":
            resp = SQLAgent().sql(df, user_msg)
        elif tool == "Visualization":
            resp = VizAgent().viz(df, user_msg)
        elif tool == "Insights":
            resp = InsightsAgent().insights(df)
        else:
            resp = ChatAgent().chat(user_msg, df)

        session_state["chat_history"].append(("assistant", resp))
        return jsonify({"status": "success", "response": resp})
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        session_state["chat_history"].append(("assistant", error_msg))
        return jsonify({"status": "error", "response": error_msg})

@app.route("/prompt", methods=["POST"])
def quick_prompt():
    prompt = request.json.get("prompt", "")
    tool = session_state["tool"]
    session_state["chat_history"].append(("user", prompt))

    try:
        df = session_state["df"]
        if tool == "Analysis":
            resp = DataAnalysisAgent().analyze(df, prompt)
        elif tool == "EDA":
            resp = EDAAgent().eda(df, prompt)
        elif tool == "SQL":
            resp = SQLAgent().sql(df, prompt)
        elif tool == "Visualization":
            resp = VizAgent().viz(df, prompt)
        elif tool == "Insights":
            resp = InsightsAgent().insights(df)
        else:
            resp = ChatAgent().chat(prompt, df)

        session_state["chat_history"].append(("assistant", resp))
        return jsonify({"status": "success", "response": resp})
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}"
        session_state["chat_history"].append(("assistant", error_msg))
        return jsonify({"status": "error", "response": error_msg})

@app.route("/clear", methods=["POST"])
def clear_chat():
    session_state["chat_history"] = []
    session_state["df"] = None
    session_state["file_name"] = None
    return jsonify({"status": "success", "message": "Chat cleared!"})

if __name__ == "__main__":
    app.run(debug=True)

