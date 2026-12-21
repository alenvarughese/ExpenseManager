from functools import lru_cache
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
@lru_cache(maxsize=1)
def model_data():
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.ensemble import RandomForestClassifier
    data = pd.read_csv(settings.BASE_DIR / 'dataset.csv').dropna(subset=['clean_description','category'])
    vectorizer = TfidfVectorizer(stop_words='english')
    X = vectorizer.fit_transform(data.clean_description)
    model = RandomForestClassifier(n_estimators=30, random_state=42, n_jobs=1).fit(X, data.category)
    return vectorizer, model
class PredictCategory(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        description = request.data.get('description', '')
        if not isinstance(description, str) or not description.strip() or len(description)>500:
            return Response({'error':'Invalid description'}, status=400)
        vectorizer, model = model_data()
        return Response({'predicted_category': model.predict(vectorizer.transform([description]))[0]})
class UpdateDataset(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        return Response({'error':'Shared dataset updates disabled for privacy'}, status=403)
