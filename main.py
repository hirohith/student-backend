from fastapi import FastAPI , HTTPException #FastAPI is a class
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os


load_dotenv()

# pair of localhost ip address and and port called socket
app= FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"], # Or specify ["GET", "POST"]
    allow_headers=["*"], # Or specify specific headers
) #app is a object 

connection = psycopg2.connect(
    os.getenv("DATABASE_URL")
)
cursor = connection.cursor()

class Student(BaseModel):#it is created for datavalidation when we write in postmen mahesh then it not worked then we make it class and inherit basemodel
    id: int = None
    name: str = None    
    course: str = None



# Get all students
@app.get('/students')
def get_all_students():
    cursor.execute('SELECT * FROM students')#pass keyword - it satisfies the requirement of developer and python  deadlock ooccur ho jayega  abhi code ready nhi hai isliye
    rows = cursor.fetchall()
    print(rows) #[(),(),()] it returns [(101, 'Steve Jobs', 'AI')]
    # [{'id':'101','name':'Steve Jobs','course','AI'}] isme convert karna hai list ko dictiionary me
    result = []
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })# Array se dictionary me convert kiya hai json format me karne ke liye 
    return result 



# Get Single Student 
@app.get('/students/{id}')#decorator a function that call another function
def get_single_student(id:int): #   :int is a data  validation #id is in string we convert it into integer 
    try:
        cursor.execute('SELECT * FROM students WHERE id=%s',(id,))
        row = cursor.fetchone()
        return{
            'id' : row[0],
            'name' :row[1],
            'course' :row[2]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail='Student Record Not Found')



# CREATE STUDENTS RECORDS 
@app.post('/students')
def create_student_record(student: Student): #green -class , bluestudent --object
    try:
        cursor.execute('INSERT INTO students VALUES(%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()
        return{
            'message' :'Student Record Created successfully'
        }
    except psycopg2.IntegrityError:
        connection.rollback()
        raise HTTPException(status_code=404, detail='Student Record Already Exists!')



# put and patch update the resource 
# patch for single comlumns update or partial update of records and put all columns will be updated of records in db
# Replace Student Record
@app.put('/students/{id}')
def replace_student_record(id: int, student: Student):
    try:
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s',(student.id, student.name, student.course, id))
        connection.commit()
        if(cursor.rowcount==0):
            raise HTTPException(status_code=404, detail='Student ID not Found')
        else:
            return {
                'message': 'Student Record Updated Successfully!'
            }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f'{str(e)}')#The new student id is already exists ye bhi likha sakte hai detail me or ya to aise likh sakte hai ki jo error aaye ussi ko print karwado



# Patch Student Records or Patially update students records
@app.patch('/students/{id}')
def partially_update_student_records(id: int, student: Student):
    if student.id != None:
        cursor.execute('UPDATE students SET id=%s WHERE id=%s',(student.id, id))
        connection.commit()
    if student.name != None:
        cursor.execute('UPDATE students SET name=%s WHERE id=%s',(student.name, id))
        connection.commit()
    if student.course != None:
        cursor.execute('UPDATE students SET course=%s WHERE id=%s',(student.course, id))
        connection.commit()
    return {
        'message': 'Student Record is Partially Updated!'
    }



# Delete Student Record
@app.delete('/students/{id}')
def delete_student_record(id:int):
    cursor.execute('DELETE FROM students WHERE id=%s ',(id,))
    connection.commit()
    if(cursor.rowcount==0):
        raise HTTPException(status_code=404, detail='Student ID not Found')
    else:
        return{
            'message' :'Student Record Deleted Successfully!'
        }
