import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from collections import Counter
import json
import logging
from backend.db import get_db_connection

logger = logging.getLogger(__name__)

class EmailAnalytics:
    def get_stats(self):
        """Get overall statistics about email analysis"""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get total counts and high confidence predictions
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total,
                        SUM(CASE WHEN prediction = 'phishing' THEN 1 ELSE 0 END) as phishing,
                        SUM(CASE WHEN prediction = 'legitimate' THEN 1 ELSE 0 END) as legitimate,
                        SUM(CASE WHEN prediction = 'legitimate' AND confidence >= 0.7 THEN 1 ELSE 0 END) as high_conf_legitimate
                    FROM predictions
                    WHERE timestamp >= date('now', '-30 day')
                """)
                total, phishing, legitimate, high_conf_legitimate = cursor.fetchone() or (0, 0, 0, 0)
                
                # Calculate detection accuracy for legitimate emails
                legitimate_accuracy = (high_conf_legitimate / legitimate * 100) if legitimate > 0 else 0
                
                return {
                    "total_analyzed": total or 0,
                    "phishing_detected": phishing or 0,
                    "legitimate_emails": legitimate or 0,
                    "accuracy": round(legitimate_accuracy, 1)
                }
        except Exception as e:
            logger.error('Error getting statistics: %s', str(e))
            return {
                "total_analyzed": 0,
                "phishing_detected": 0,
                "legitimate_emails": 0,
                "accuracy": 0.0
            }
    
    def get_common_patterns(self):
        """Analyze common patterns in emails"""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT email_text, prediction 
                    FROM predictions
                    WHERE timestamp >= date('now', '-30 day')
                """)
                rows = cursor.fetchall()
                
                patterns = []
                indicators = {
                    "Urgency language": ["urgent", "immediate", "warning", "alert"],
                    "Account verification": ["verify", "confirm", "account"],
                    "Password related": ["password", "login", "credentials"],
                    "Click link request": ["click", "link", "http", "https"],
                    "Financial related": ["bank", "payment", "transfer", "money"]
                }
                
                for text, prediction in rows:
                    text_lower = text.lower()
                    for pattern_name, keywords in indicators.items():
                        if any(keyword in text_lower for keyword in keywords):
                            patterns.append((pattern_name, prediction == "phishing"))
                
                pattern_counts = Counter(patterns)
                return [
                    {
                        "pattern": pattern[0],
                        "is_phishing": pattern[1],
                        "count": count
                    }
                    for (pattern, is_phishing), count in pattern_counts.most_common(10)
                ]
        except Exception as e:
            logger.error('Error analyzing patterns: %s', str(e))
            return []

    def get_historical_data(self):
        """Get historical detection rates"""
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get daily counts for the last 30 days
                cursor.execute("""
                    WITH RECURSIVE dates(date) AS (
                        SELECT date('now', '-29 days')
                        UNION ALL
                        SELECT date(date, '+1 day')
                        FROM dates
                        WHERE date < date('now')
                    )
                    SELECT 
                        dates.date,
                        COUNT(CASE WHEN prediction = 'phishing' THEN 1 END) as phishing_count,
                        COUNT(CASE WHEN prediction = 'legitimate' THEN 1 END) as legitimate_count
                    FROM dates
                    LEFT JOIN predictions ON date(predictions.timestamp) = dates.date
                    GROUP BY dates.date
                    ORDER BY dates.date
                """)
                
                rows = cursor.fetchall()
                
                dates = []
                phishing_rates = []
                legitimate_rates = []
                
                for row in rows:
                    dates.append(row[0])
                    phishing_rates.append(row[1])
                    legitimate_rates.append(row[2])
                
                return {
                    'dates': dates,
                    'phishing_rates': phishing_rates,
                    'legitimate_rates': legitimate_rates
                }
                
        except Exception as e:
            logger.error('Error getting historical data: %s', str(e))
            return {
                'dates': [],
                'phishing_rates': [],
                'legitimate_rates': []
            }

    def get_phishing_indicators(self):
        """Get common phishing indicators and their frequencies"""
        indicators = [
            {
                "name": "Urgency Language",
                "description": "Uses urgent or threatening language",
                "risk_level": "high",
                "keywords": ["urgent", "immediate", "now", "warning", "alert"]
            },
            {
                "name": "Account Verification",
                "description": "Requests to verify account details",
                "risk_level": "high",
                "keywords": ["verify", "confirm", "account", "login"]
            },
            {
                "name": "Financial Information",
                "description": "Requests for financial or payment info",
                "risk_level": "high",
                "keywords": ["bank", "credit", "payment", "transfer"]
            },
            {
                "name": "Generic Greeting",
                "description": "Uses generic or missing greeting",
                "risk_level": "medium",
                "keywords": ["dear user", "dear customer", "dear sir", "dear madam"]
            },
            {
                "name": "Link Manipulation",
                "description": "Contains suspicious links or URLs",
                "risk_level": "high",
                "keywords": ["click here", "login here", "verify here"]
            }
        ]
        
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT email_text 
                    FROM predictions 
                    WHERE prediction = 'phishing'
                    AND timestamp >= date('now', '-30 day')
                """)
                phishing_emails = cursor.fetchall()
                
                total_emails = len(phishing_emails)
                if total_emails > 0:
                    for indicator in indicators:
                        count = sum(1 for email in phishing_emails 
                                  if any(kw in email[0].lower() for kw in indicator["keywords"]))
                        indicator["frequency"] = round((count / total_emails) * 100, 1)
                else:
                    for indicator in indicators:
                        indicator["frequency"] = 0
                        
                return indicators
        except Exception as e:
            logger.error('Error getting phishing indicators: %s', str(e))
            return [dict(indicator, frequency=0) for indicator in indicators]
