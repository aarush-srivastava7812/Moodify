# Moodify · local Flask example

Adapted from [hemmanuel5/moodify_app](https://github.com/hemmanuel5/moodify_app). The example uses precomputed mood predictions and supports CSV export.

Place the training script’s output at `input data/data_2_with_predicted_mood.csv` with columns `track_name`, `artists` and `predicted_mood`. The `explicit` column is optional. Install the dependencies in `deployment/requirements.txt` and run `python "py script/moodify_app.py"`. Open http://localhost:5001 and select a mood.

## References

The development of the moodify app was influenced and guided by discussions and assistance from the following sources:

- ChatGPT and the OpenAI community
- Reddit communities: r/python, r/flask
- Training data by Maharshi Pandya on Hugging Face
- Test data from Vatsal Mavani’s music recommendation example on Kaggle
- [Medium Article](https://towardsdatascience.com/build-your-first-mood-based-music-recommendation-system-in-python-26a427308d96)
- [Research on audio features and logistic regression](https://www.researchgate.net/publication/370450676)
