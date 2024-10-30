---
title: Weather Forecasting
emoji: 📈
colorFrom: gray
colorTo: green
sdk: docker
pinned: false
short_description: weather forecasting app for city of Utrecht
---
added the raw data to the preprocessing
no benzeen is fetched anymore as the data is not being recorded so it doesn't appear in the fetched labels --> deleted from the columns to be deleted

HOW TO RUN THE CODE:
right now the working file that is being loaded in the application is app_visualize_data.py, currently thi file has a 'login as admin' button but for the life of me i didn't manage to make it work. Everything eles runs correctly

the other file app.py is the one that i started building for the predictions. The fetching data correctly fetches the data, and the preprocessing does a good job until the pickle files need to be loaded. The pickle files are currently loaded in git large files which i didn't manage to install yesterday. If you want to eun this file instead you can do so by changing it in the docker, watch out that the .txt file needs to be up to date with what you are running. The requirements.txt file is not up to date with app.py!!!
For running app.py i was just using a main at the bottom to check the functionality of the code. I also added a thing to plot it if you want toactually display it. ONce that this section is done it ca be transfered to the other file that is now wotking, because otherwise it takes long to comiple it (might be just a me problem)

Check out the configuration reference at https://huggingface.co/docs/hub/spaces-config-reference
