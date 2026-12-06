const logout=document.createElement('button');logout.type='button';logout.className='font-button';logout.textContent='Вийти';logout.setAttribute('aria-label','Вийти з приватного каталогу');
logout.addEventListener('click',async()=>{logout.disabled=true;try{const response=await fetch('/recipe/_auth/logout',{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},body:'{}'});if(!response.ok)throw Error('Logout failed');location.reload();}catch{logout.textContent='Спробуйте ще раз';logout.disabled=false;}});
document.querySelector('.header')?.append(logout);
window.addEventListener('pageshow',event=>{if(event.persisted)location.reload();});
