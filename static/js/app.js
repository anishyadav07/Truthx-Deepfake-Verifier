// Small UI behaviors: file preview and score animation
document.addEventListener('DOMContentLoaded', function(){
  const fileDrop = document.querySelector('.file-drop');
  const fileInput = document.querySelector('.file-input');
  const previewThumb = document.querySelector('.preview-thumb');
  const previewName = document.querySelector('.preview-name');
  const overlay = createOverlay();
  document.body.appendChild(overlay);

  if(fileDrop && fileInput){
    fileDrop.addEventListener('click', ()=> fileInput.click());
    fileInput.addEventListener('change', ()=>{
      const file = fileInput.files[0];
      if(!file) return;
      previewName.textContent = file.name;
      if(file.type.startsWith('image/')){
        const reader = new FileReader();
        reader.onload = ()=>{
          previewThumb.style.backgroundImage = `url(${reader.result})`;
          previewThumb.style.backgroundSize = 'cover';
          previewThumb.textContent = '';
        }
        reader.readAsDataURL(file);
      } else {
        previewThumb.textContent = file.type.split('/')[1] || 'FILE';
      }
    })
  }

  // Intercept form submit to show upload progress and load response HTML
  const forms = document.querySelectorAll('form.uploader');
  forms.forEach(form=>{
    form.addEventListener('submit', function(e){
      e.preventDefault();
      const fm = new FormData(form);
      const xhr = new XMLHttpRequest();
      xhr.open('POST', form.action || '/upload');
      xhr.responseType = 'document';

      xhr.upload.onprogress = function(ev){
        if(ev.lengthComputable){
          const percent = Math.round((ev.loaded/ev.total)*100);
          setOverlayProgress(percent);
        }
      }

      xhr.onloadstart = function(){
        showOverlay();
        setOverlayProgress(3);
      }

      xhr.onload = function(){
        // replace document with response HTML (success page)
        if(xhr.status >= 200 && xhr.status < 300){
          document.open();
          document.write(xhr.response.documentElement.outerHTML);
          document.close();
        } else {
          hideOverlay();
          alert('Upload failed: '+xhr.statusText);
        }
      }

      xhr.onerror = function(){
        hideOverlay();
        alert('Upload error');
      }

      xhr.send(fm);
    })
  })

  // animate score display on success page
  const scoreCircle = document.querySelector('.score-circle');
  if(scoreCircle){
    scoreCircle.setAttribute('data-animate','true');
    // animate numeric counter
    const scoreEl = scoreCircle.querySelector('.score-value');
    if(scoreEl){
      const raw = scoreEl.textContent.trim().replace('%','');
      const target = isNaN(parseFloat(raw)) ? null : parseFloat(raw);
      if(target !== null){
        scoreEl.textContent = '0%';
        animateCounter(scoreEl, target, 900);
      }
    }
  }
});

function animateCounter(el, target, duration){
  const start = performance.now();
  const from = 0;
  function step(now){
    const t = Math.min((now-start)/duration,1);
    const val = Math.round(from + (target-from)*easeOutCubic(t));
    el.textContent = val + '%';
    if(t < 1){
      requestAnimationFrame(step);
    } else {
      el.classList.add('animate');
      setTimeout(()=>el.classList.remove('animate'),500);
    }
  }
  requestAnimationFrame(step);
}

function easeOutCubic(t){ return 1 - Math.pow(1-t,3); }

function createOverlay(){
  const ov = document.createElement('div');
  ov.className = 'overlay';
  ov.innerHTML = `
    <div class="progress-card">
      <div class="spinner"></div>
      <div style="margin-top:12px;font-weight:600;color:#e6eef8">Uploading...</div>
      <div class="progress-bar"><div class="progress-fill"></div></div>
      <div style="margin-top:8px;color:rgba(230,238,248,0.7)" class="progress-text">0%</div>
    </div>`;
  return ov;
}

function showOverlay(){
  document.querySelector('.overlay').classList.add('active');
}

function hideOverlay(){
  const ov = document.querySelector('.overlay');
  ov.classList.remove('active');
  ov.querySelector('.progress-fill').style.width = '0%';
  ov.querySelector('.progress-text').textContent = '0%';
}

function setOverlayProgress(p){
  const ov = document.querySelector('.overlay');
  if(!ov) return;
  ov.classList.add('active');
  const fill = ov.querySelector('.progress-fill');
  const text = ov.querySelector('.progress-text');
  fill.style.width = p + '%';
  text.textContent = p + '%';
}
