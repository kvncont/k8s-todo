from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import boto3
import uuid
import os

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
DYNAMO_TABLE = os.getenv("DYNAMO_TABLE", "todos")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
table = dynamodb.Table(DYNAMO_TABLE)

app = FastAPI()

class Todo(BaseModel):
    title: str
    description: str = ""
    done: bool = False

@app.get("/todos")
def get_todos():
    response = table.scan()
    return response.get("Items", [])


@app.get("/todos/{todo_id}")
def get_todo(todo_id: str):
    response = table.get_item(Key={"id": todo_id})
    if "Item" not in response:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return response["Item"]

@app.post("/todos")
def create_todo(todo: Todo):
    todo_id = str(uuid.uuid4())
    item = {**todo.dict(), "id": todo_id}
    table.put_item(Item=item)
    return item

@app.put("/todos/{todo_id}")
def update_todo(todo_id: str, todo: Todo):
    response = table.update_item(
        Key={"id": todo_id},
        UpdateExpression="set title=:t, description=:d, done=:done",
        ExpressionAttributeValues={
            ":t": todo.title,
            ":d": todo.description,
            ":done": todo.done,
        },
        ReturnValues="ALL_NEW",
    )
    return response["Attributes"]

@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: str):
    response = table.delete_item(Key={"id": todo_id})
    return {"message": "Tarea eliminada"}
