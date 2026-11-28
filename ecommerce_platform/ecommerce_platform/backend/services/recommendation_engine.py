import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import TruncatedSVD
from scipy.sparse import csr_matrix
from collections import defaultdict


class RecommendationEngine:
    def __init__(self):
        self.user_item_matrix = None
        self.product_features = None
        self.svd_model = None
        self.scaler = StandardScaler()

    def build_user_item_matrix(self, behaviors):
        """Build user-item interaction matrix from behaviors"""
        action_weights = {
            'view': 1.0,
            'click': 2.0,
            'wishlist': 3.0,
            'add_to_cart': 4.0,
            'purchase': 5.0
        }

        data = []
        for b in behaviors:
            weight = action_weights.get(b.action, 1.0)
            if b.rating:
                weight = weight * (b.rating / 5.0)
            data.append({
                'user_id': b.user_id,
                'product_id': b.product_id,
                'score': weight
            })

        if not data:
            return None

        df = pd.DataFrame(data)
        df = df.groupby(['user_id', 'product_id'])['score'].sum().reset_index()
        matrix = df.pivot(index='user_id', columns='product_id', values='score').fillna(0)
        return matrix

    def collaborative_filtering(self, user_id, behaviors, products, top_n=8):
        """User-based collaborative filtering"""
        matrix = self.build_user_item_matrix(behaviors)
        if matrix is None or user_id not in matrix.index:
            return self.popular_products(behaviors, products, top_n)

        user_similarity = cosine_similarity(matrix)
        user_similarity_df = pd.DataFrame(
            user_similarity, index=matrix.index, columns=matrix.index
        )

        if user_id not in user_similarity_df.index:
            return self.popular_products(behaviors, products, top_n)

        similar_users = user_similarity_df[user_id].sort_values(ascending=False)[1:11]
        user_products = set(matrix.loc[user_id][matrix.loc[user_id] > 0].index)
        recommendations = defaultdict(float)

        for sim_user, sim_score in similar_users.items():
            sim_user_products = matrix.loc[sim_user]
            for pid, score in sim_user_products.items():
                if score > 0 and pid not in user_products:
                    recommendations[pid] += sim_score * score

        sorted_recs = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)
        recommended_ids = [pid for pid, _ in sorted_recs[:top_n]]

        result = []
        for p in products:
            if p.id in recommended_ids:
                result.append(p)

        if len(result) < top_n:
            popular = self.popular_products(behaviors, products, top_n - len(result))
            existing_ids = {p.id for p in result}
            result.extend([p for p in popular if p.id not in existing_ids])

        return result[:top_n]

    def content_based_filtering(self, product_id, products, top_n=8):
        """Content-based filtering using product features"""
        if not products:
            return []

        product_map = {p.id: p for p in products}
        if product_id not in product_map:
            return products[:top_n]

        features = []
        for p in products:
            features.append({
                'id': p.id,
                'price': p.price,
                'rating': p.rating or 0,
                'category_id': p.category_id,
                'rating_count': p.rating_count or 0
            })

        df = pd.DataFrame(features).set_index('id')
        # One-hot encode category
        cat_dummies = pd.get_dummies(df['category_id'], prefix='cat')
        df = pd.concat([df.drop('category_id', axis=1), cat_dummies], axis=1)

        scaled = self.scaler.fit_transform(df)
        similarity = cosine_similarity(scaled)
        sim_df = pd.DataFrame(similarity, index=df.index, columns=df.index)

        if product_id not in sim_df.index:
            return products[:top_n]

        similar = sim_df[product_id].sort_values(ascending=False)[1:top_n + 1]
        similar_ids = list(similar.index)

        result = [p for p in products if p.id in similar_ids]
        return result[:top_n]

    def popular_products(self, behaviors, products, top_n=8):
        """Fallback: popularity-based recommendations"""
        if not behaviors:
            return sorted(products, key=lambda p: p.rating or 0, reverse=True)[:top_n]

        action_weights = {'view': 1, 'click': 2, 'wishlist': 3, 'add_to_cart': 4, 'purchase': 5}
        scores = defaultdict(float)

        for b in behaviors:
            scores[b.product_id] += action_weights.get(b.action, 1)

        sorted_ids = sorted(scores, key=scores.get, reverse=True)[:top_n]
        product_map = {p.id: p for p in products}

        result = [product_map[pid] for pid in sorted_ids if pid in product_map]
        if len(result) < top_n:
            existing = {p.id for p in result}
            extras = sorted(
                [p for p in products if p.id not in existing],
                key=lambda p: p.rating or 0, reverse=True
            )
            result.extend(extras[:top_n - len(result)])

        return result[:top_n]

    def matrix_factorization(self, user_id, behaviors, products, top_n=8):
        """SVD-based matrix factorization"""
        matrix = self.build_user_item_matrix(behaviors)
        if matrix is None or len(matrix) < 3:
            return self.popular_products(behaviors, products, top_n)

        try:
            n_components = min(10, min(matrix.shape) - 1)
            svd = TruncatedSVD(n_components=n_components, random_state=42)
            user_factors = svd.fit_transform(matrix)
            item_factors = svd.components_.T

            user_idx_map = {uid: i for i, uid in enumerate(matrix.index)}
            item_idx_map = {pid: i for i, pid in enumerate(matrix.columns)}

            if user_id not in user_idx_map:
                return self.popular_products(behaviors, products, top_n)

            u_idx = user_idx_map[user_id]
            scores = np.dot(user_factors[u_idx], item_factors.T)

            user_products = set(matrix.loc[user_id][matrix.loc[user_id] > 0].index)
            product_scores = {
                pid: scores[item_idx_map[pid]]
                for pid in matrix.columns
                if pid not in user_products and pid in item_idx_map
            }

            top_ids = sorted(product_scores, key=product_scores.get, reverse=True)[:top_n]
            product_map = {p.id: p for p in products}
            return [product_map[pid] for pid in top_ids if pid in product_map]

        except Exception:
            return self.popular_products(behaviors, products, top_n)


class BehaviorAnalyzer:
    def analyze_user_segments(self, users, behaviors, orders):
        """Segment users based on RFM analysis"""
        if not orders:
            return {}

        order_data = []
        for o in orders:
            order_data.append({
                'user_id': o.user_id,
                'amount': o.total_amount,
                'date': o.created_at
            })

        df = pd.DataFrame(order_data)
        if df.empty:
            return {}

        now = pd.Timestamp.utcnow().tz_localize(None)
        rfm = df.groupby('user_id').agg(
            recency=('date', lambda x: (now - pd.to_datetime(x).max()).days),
            frequency=('date', 'count'),
            monetary=('amount', 'sum')
        ).reset_index()

        # Score 1-4
        for col in ['recency', 'frequency', 'monetary']:
            try:
                if col == 'recency':
                    rfm[f'{col}_score'] = pd.qcut(rfm[col], 4, labels=[4, 3, 2, 1], duplicates='drop')
                else:
                    rfm[f'{col}_score'] = pd.qcut(rfm[col], 4, labels=[1, 2, 3, 4], duplicates='drop')
            except Exception:
                rfm[f'{col}_score'] = 2

        rfm['rfm_score'] = (
            rfm['recency_score'].astype(int) +
            rfm['frequency_score'].astype(int) +
            rfm['monetary_score'].astype(int)
        )

        def segment(score):
            if score >= 10: return 'Champions'
            elif score >= 7: return 'Loyal Customers'
            elif score >= 5: return 'Potential Loyalists'
            elif score >= 3: return 'At Risk'
            else: return 'Lost'

        rfm['segment'] = rfm['rfm_score'].apply(segment)
        return rfm.set_index('user_id').to_dict('index')

    def analyze_product_performance(self, products, behaviors, orders):
        """Analyze product performance metrics"""
        metrics = {}
        for p in products:
            p_behaviors = [b for b in behaviors if b.product_id == p.id]
            views = sum(1 for b in p_behaviors if b.action == 'view')
            purchases = sum(1 for b in p_behaviors if b.action == 'purchase')
            cart_adds = sum(1 for b in p_behaviors if b.action == 'add_to_cart')

            metrics[p.id] = {
                'name': p.name,
                'views': views,
                'purchases': purchases,
                'cart_adds': cart_adds,
                'conversion_rate': round((purchases / views * 100) if views > 0 else 0, 2),
                'cart_abandonment': round(((cart_adds - purchases) / cart_adds * 100) if cart_adds > 0 else 0, 2),
                'revenue': round(p.price * purchases, 2),
                'rating': p.rating or 0
            }
        return metrics

    def get_sales_trend(self, orders):
        """Get daily sales trend"""
        if not orders:
            return []

        data = [{'date': o.created_at.date(), 'amount': o.total_amount} for o in orders]
        df = pd.DataFrame(data)
        trend = df.groupby('date')['amount'].agg(['sum', 'count']).reset_index()
        trend.columns = ['date', 'revenue', 'orders']
        return [
            {'date': str(r['date']), 'revenue': round(r['revenue'], 2), 'orders': int(r['orders'])}
            for _, r in trend.iterrows()
        ]

    def get_category_distribution(self, behaviors, products):
        """Get behavior distribution by category"""
        product_map = {p.id: p for p in products}
        dist = defaultdict(lambda: defaultdict(int))

        for b in behaviors:
            p = product_map.get(b.product_id)
            if p and p.category:
                dist[p.category.name][b.action] += 1

        return {cat: dict(actions) for cat, actions in dist.items()}
