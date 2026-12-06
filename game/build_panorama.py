import os
import base64

# Пути
img_dir = os.path.join("game", "images", "panorama")
html_out = os.path.join("game", "html", "panorama.html")

# Имена файлов в твоем порядке
faces = [
    "panorama_1.png", # Right
    "panorama_3.png", # Left
    "panorama_4.png", # Top
    "panorama_5.png", # Bottom
    "panorama_0.png", # Front
    "panorama_2.png"  # Back
]

base64_imgs = []

for fname in faces:
    fpath = os.path.join(img_dir, fname)
    with open(fpath, "rb") as f:
        encoded = base64.b64encode(f.read()).decode('utf-8')
        base64_imgs.append(f"data:image/png;base64,{encoded}")

html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>360 Panorama</title>
<style>
  html,body{{height:100%;margin:0;background:#0e1013;overflow:hidden}}
  #view{{position:fixed;inset:0;cursor:grab;touch-action:none}}
  #view.dragging{{cursor:grabbing}}
</style>
</head>
<body>
<div id="view"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function(){{
  var IMAGES = {base64_imgs};

  var view = document.getElementById('view');
  var renderer, scene, camera, lon = 0, lat = 0, fov = 75;
  var dragging = false, lastX = 0, lastY = 0, vLon = 0, vLat = 0;
  var target = new THREE.Vector3();

  function init(){{
    renderer = new THREE.WebGLRenderer({{antialias:true}});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    view.appendChild(renderer.domElement);

    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(fov, window.innerWidth/window.innerHeight, 0.1, 100);

    var loaded = 0;
    var materials = [];
    
    IMAGES.forEach(function(src, idx){{
      var img = new Image();
      img.onload = function(){{
        var tex = new THREE.CanvasTexture(img);
        tex.encoding = THREE.sRGBEncoding;
        materials[idx] = new THREE.MeshBasicMaterial({{map: tex, side: THREE.BackSide}});
        loaded++;
        if(loaded === 6){{
          var geometry = new THREE.BoxGeometry(10, 10, 10);
          // Three.js BoxGeometry Face order: px, nx, py, ny, pz, nz
          var skybox = new THREE.Mesh(geometry, materials);
          scene.add(skybox);
          animate();
        }}
      }};
      img.src = src;
    }});

    window.addEventListener('resize', onResize);
  }}

  function onResize(){{
    camera.aspect = window.innerWidth/window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }}

  function animate(){{
    requestAnimationFrame(animate);
    if(!dragging){{
      lon += vLon; lat += vLat;
      vLon *= 0.92; vLat *= 0.92;
    }}
    lat = Math.max(-89.9, Math.min(89.9, lat));
    var phi = THREE.MathUtils.degToRad(90 - lat);
    var theta = THREE.MathUtils.degToRad(lon);
    target.setFromSphericalCoords(1, phi, theta);
    camera.lookAt(target);
    renderer.render(scene, camera);
  }}

  view.addEventListener('pointerdown', function(e){{ 
    dragging = true; lastX = e.clientX; lastY = e.clientY; vLon = vLat = 0; 
    view.classList.add('dragging');
  }});
  
  view.addEventListener('pointermove', function(e){{
    if(!dragging) return;
    vLon = -(e.clientX - lastX) * (fov / 800) * 12;
    vLat = (e.clientY - lastY) * (fov / 800) * 12;
    lon += vLon; lat += vLat;
    lastX = e.clientX; lastY = e.clientY;
  }});

  window.addEventListener('pointerup', function(){{ 
    dragging = false; view.classList.remove('dragging');
  }});

  view.addEventListener('wheel', function(e){{
    e.preventDefault();
    fov = Math.max(30, Math.min(100, fov + e.deltaY * 0.05));
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }}, {{passive:false}});

  init();
}})();
</script>
</body>
</html>
"""

os.makedirs(os.path.dirname(html_out), exist_ok=True)
with open(html_out, "w", encoding="utf-8") as f:
    f.write(html_content)

print("Готово! HTML панорама сгенерирована без CORS проблем.")