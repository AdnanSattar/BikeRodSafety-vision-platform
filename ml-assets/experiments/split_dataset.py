import random, shutil, os

imgs = os.listdir("images")
random.shuffle(imgs)
split = int(0.8 * len(imgs))

for s, name in [(imgs[:split], "train"), (imgs[split:], "val")]:
    os.makedirs(f"images/{name}", exist_ok=True)
    os.makedirs(f"labels/{name}", exist_ok=True)
    for img in s:
        shutil.move(f"images/{img}", f"images/{name}/{img}")
        shutil.move(
            f"labels/{img.rsplit('.',1)[0]}.txt",
            f"labels/{name}/{img.rsplit('.',1)[0]}.txt",
        )
