from flask import Flask,redirect,render_template,request
import mysql.connector
import random
import threading
import time

app= Flask(__name__)

timelimiter = []

try:
    conn=mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="db_url_shortner"
    )
except Exception as e:
    print("Unable to connec to server")

def timelimiterfun():
    connectionstate = 0
    while(1):
        if conn:
            if connectionstate==0:
                cursor = conn.cursor()
                if cursor:
                    connectionstate=1
                else:
                    connectionstate=0
            else:
                for i in timelimiter:
                    if(i[1]>0):
                        i[1]=i[1]-1
                    else:
                        result = cursor.callproc('sp_deleter',(i[0],0))
                        if(result[1]==200):
                            conn.commit()
                            print(result)
                            timelimiter.remove(i)
                            print(timelimiter)
                            print("Deleted")
                        else:
                            print("Something is wrong")
        else:
            connectionstate=0
            return {"data":"Internal Server Error"}
        
                
                
        time.sleep(60)
        print("looping")
    


@app.route('/page',methods=['GET'])
def urlcreaterpage():
    return render_template('index.html')

@app.route('/generateurl',methods=['POST'])
def generateurl():
    data = request.get_json()
    url = data["url"]
    timelimit = data["timelimit"]
    shorturl = random.randrange(1,100000)
    if conn:
        cursor = conn.cursor()
    else:
        return {"data":"Internal Server Error"}
    result = cursor.callproc('sp_create_url',(shorturl,url,0,timelimit,0))
    if(result[4]==200):
        if(int(result[3])!=0):
            temp=[]
            temp.append(shorturl)
            temp.append(int(result[3]))
            timelimiter.append(temp)
        conn.commit()
        cursor.close()
        return {"data":f"http://localhost:5000/{shorturl}"} 
    else:
        return {"data":"Internal server error"}

@app.route('/favicon.ico')
def favicon():
    return "", 204


@app.route('/<code>',methods=['GET'])
def fun(code):
    if conn:
        cursor = conn.cursor()
    else:
        return {"data":"Internal Server Error"}
    result1 = cursor.callproc('sp_get_short_url',(code,0,0))

    if(result1[2]==200):
        result2 = cursor.callproc('sp_count_increser',(code,0))
        if(result2):
            conn.commit()
            cursor.close()
            return redirect(result1[1],302)
        else:
            return {"data":"code is invalid"}
    else:
        cursor.close()
        return {"data":"Something is wrong"}
    

@app.route('/dashboard/<code>',methods=['GET'])
def dashboard(code):
    if conn:
        cursor = conn.cursor()
    else:
        return {"data":"Internal Server Error"}
    
    result1 = cursor.callproc('sp_get_details',(code,0))

    for i in timelimiter:
        if code == i[0]:
            return str(result1[1])+" "+str(timelimiter)
        else:
            return "Not valid code"



if __name__ == "__main__":
    thread=threading.Thread(target=timelimiterfun,daemon=True,args=())
    thread.start()
    app.run(debug=True)
