import azure.functions as func
import azure.functions.decorators as dec
from openai import OpenAI
import json
import os

app = dec.FunctionApp()

@app.function_name(name="openai_proxy")
@app.route(route="openai_proxy", auth_level=func.AuthLevel.FUNCTION)
def openai_proxy(req: func.HttpRequest) -> func.HttpResponse:

    # Read JSON body
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Invalid JSON body", status_code=400)

    prompt = body.get("prompt")
    if not prompt:
        return func.HttpResponse("Missing 'prompt' field", status_code=400)

    # Load project API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return func.HttpResponse("Missing API key on server", status_code=500)

    client = OpenAI(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model="gpt-5-nano",
            messages=[{"role": "user", "content": prompt}]
        )

        # NEW SDK syntax fix
        answer = response.choices[0].message.content

    except Exception as e:
        return func.HttpResponse(f"Error calling OpenAI: {e}", status_code=500)

    return func.HttpResponse(
        json.dumps({"response": answer}),
        mimetype="application/json"
    )
