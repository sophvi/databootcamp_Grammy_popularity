## Models and Methods

For this project, we used logistic regression to predict whether a song nominated for the Grammy Award for Song of the Year would win. We chose logistic regression because our dependent variable is binary, meaning that a song either wins (1) or does not win (0). This model also allows us to estimate the probability of each song winning based on different factors.

### Data Preparation

Before building our models, we combined the Grammy nomination dataset with Billboard Hot 100 data. We matched songs based on their titles and artist names. Since some songs were listed differently across the two datasets, we cleaned the names and manually reviewed the unmatched songs. After making these corrections, we successfully matched 344 out of 379 nominations.

To measure song popularity, we collected Billboard chart information from the two calendar years before each Grammy ceremony. We chose this time period to avoid using information that became available after the awards. For songs that could not be matched, we assigned zero chart weeks and a chart ranking of 101. However, this is a limitation of our dataset, as an unmatched song does not necessarily mean that it never appeared on Billboard.

### Model Selection

We created three logistic regression models to compare how different factors affect our ability to predict Grammy winners.

**Model 1: Historical Grammy Recognition**

The first model focuses on an artist's previous success at the Grammys. The independent variables include:

- Number of previous Song of the Year nominations
- Number of previous Song of the Year wins
- Number of nominees in the ceremony

The purpose of this model is to see whether artists who have received Grammy recognition in the past are more likely to win again.

**Model 2: Billboard Popularity**

The second model focuses on the commercial success of a song. The independent variables include:

- Whether the song was matched with Billboard Hot 100 data
- Highest chart position
- Number of weeks on the chart
- Number of weeks in the top 10
- Number of weeks at number one
- Number of nominees in the ceremony

With this model, we wanted to see whether more popular songs have a higher chance of winning a Grammy. Our initial expectation was that songs that ranked higher and stayed on the charts longer would be more likely to win.

**Model 3: Combined Model**

The third model combines the variables from the first two models. The goal is to determine whether using both historical Grammy recognition and Billboard popularity leads to better predictions than using either type of information separately.

### Model Implementation

We used Python and the scikit-learn library to build our logistic regression models. Before training, we standardized the independent variables because they were measured on different scales. For example, the number of weeks on Billboard can be much larger than the number of previous Grammy wins.

We divided our dataset into a training set and a testing set:

- **Training set:** 1959–2016 (295 nominations)
- **Testing set:** 2017–2026 (76 nominations)

We decided to split the data by year rather than randomly because we wanted to simulate how the model would work in a real-life prediction. In other words, we wanted to use past Grammy results to predict future winners. We excluded the 2027 nominations because the winners have not been announced yet.

After training each model, we calculated the predicted probability of winning for each nominee in the testing set. For each ceremony, the song with the highest predicted probability was selected as the predicted winner. If multiple songs had the same highest probability, we accounted for the tie rather than automatically selecting the first song.

### Model Evaluation

To compare the performance of our three models, we used accuracy, ROC-AUC, F1 score, average precision, and winner selection accuracy.

One challenge with our dataset is that there are significantly more losing nominees than winning nominees. As a result, a model could achieve relatively high accuracy simply by predicting that every song would lose. Therefore, we did not want to rely on accuracy alone.

We also measured how often the song with the highest predicted probability actually won the Grammy. Additionally, we compared our models against randomly selecting one nominee from each ceremony to see whether our predictions were better than guessing.

By comparing the three models, we aimed to understand whether Billboard popularity provides useful information when predicting Grammy winners and whether combining popularity with previous Grammy recognition improves the overall performance of the model.

