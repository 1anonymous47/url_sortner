function generte()
{
    const linkcont = document.getElementById('linkcont');
    const link = document.createElement('a');
    const url = document.getElementById('url').value;
    const timelimit = document.getElementById('timelimit').value;
    
    fetch('http://127.0.0.1:5000/generateurl', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({"url":url,"timelimit":timelimit})
    })
    .then(response => response.json())
    .then(result =>{
        linkcont.replaceChildren();
        link.textContent = result["data"];
        link.href=result["data"];
        linkcont.appendChild(link);
    } )
    
    

}