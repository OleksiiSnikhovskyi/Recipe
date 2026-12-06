const form=document.querySelector('#login-form');
form.addEventListener('submit',async event=>{
  event.preventDefault();const button=form.querySelector('button');const message=document.querySelector('#error');button.disabled=true;message.hidden=true;
  try{const response=await fetch('/recipe/_auth/login',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:form.username.value,password:form.password.value})});
    form.password.value='';if(!response.ok)throw Error('Невірний логін або пароль. Спробуйте пізніше.');window.location.reload();
  }catch(error){message.textContent=error.message==='Failed to fetch'?'Не вдалося з’єднатися. Спробуйте ще раз.':error.message;message.hidden=false;}finally{button.disabled=false;}
});
