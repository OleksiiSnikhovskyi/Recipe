const emailForm=document.querySelector('#email-form'),codeForm=document.querySelector('#code-form'),message=document.querySelector('#error'),resend=document.querySelector('#resend');
let challenge='',email='',availableAt=0;
const error=text=>{message.textContent=text;message.hidden=false;};
async function requestCode(){
  message.hidden=true;emailForm.querySelector('button').disabled=true;resend.disabled=true;
  try{const response=await fetch('/recipe/_auth/request-code',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});const payload=await response.json();if(!response.ok)throw Error(payload.error||'Не вдалося надіслати код. Спробуйте ще раз.');challenge=payload.challenge_id;availableAt=Date.now()+payload.resend_after*1000;document.querySelector('#sent-email').textContent=email;emailForm.hidden=true;codeForm.hidden=false;document.querySelector('#code').value='';document.querySelector('#code').focus();}
  catch(problem){error(problem.message==='Failed to fetch'?'Не вдалося з’єднатися. Спробуйте ще раз.':problem.message);if(!availableAt)availableAt=Date.now()+60000;}
  finally{emailForm.querySelector('button').disabled=false;}
}
emailForm.addEventListener('submit',event=>{event.preventDefault();email=document.querySelector('#email').value.trim();requestCode();});
resend.addEventListener('click',requestCode);
document.querySelector('#change-email').addEventListener('click',()=>{challenge='';codeForm.hidden=true;emailForm.hidden=false;message.hidden=true;document.querySelector('#email').focus();});
setInterval(()=>{const remaining=Math.max(0,Math.ceil((availableAt-Date.now())/1000));resend.disabled=remaining>0;resend.textContent=remaining?'Надіслати ще раз ('+remaining+' с)':'Надіслати код ще раз';},1000);
codeForm.addEventListener('submit',async event=>{event.preventDefault();message.hidden=true;const button=codeForm.querySelector('button');button.disabled=true;try{const response=await fetch('/recipe/_auth/verify-code',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:JSON.stringify({challenge_id:challenge,code:document.querySelector('#code').value})});const payload=await response.json();document.querySelector('#code').value='';if(!response.ok)throw Error(payload.error||'Не вдалося увійти.');location.reload();}catch(problem){error(problem.message==='Failed to fetch'?'Не вдалося з’єднатися. Спробуйте ще раз.':problem.message);}finally{button.disabled=false;}});
