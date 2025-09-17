from django.shortcuts import render
from .forms import UploadImageForm
from django.core.files.storage import default_storage
from django.conf import settings
from pathlib import Path
import cv2


def cartoonify_image(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255,
                                  cv2.ADAPTIVE_THRESH_MEAN_C,
                                  cv2.THRESH_BINARY, 9, 9)
    color = cv2.bilateralFilter(img, 9, 250, 250)
    cartoon = cv2.bitwise_and(color, color, mask=edges)

    cartoon_path = image_path.replace('.png', '_cartoon.png')  # or .jpg
    cv2.imwrite(cartoon_path, cartoon)
    return cartoon_path


def home(request):
    if request.method == 'POST':
        form = UploadImageForm(request.POST, request.FILES)
        if form.is_valid():
            img_file = request.FILES['image']
            path = default_storage.save(img_file.name, img_file)
            full_path = default_storage.path(path)

            cartoon_path = cartoonify_image(full_path)

            original_url = settings.MEDIA_URL + Path(path).name
            cartoon_url = settings.MEDIA_URL + Path(cartoon_path).name

            return render(request, 'cartoonify_app/index.html', {
                'form': form,
                'original': original_url,
                'cartoon': cartoon_url
            })
    else:
        form = UploadImageForm()
    return render(request, 'cartoonify_app/index.html', {'form': form})

