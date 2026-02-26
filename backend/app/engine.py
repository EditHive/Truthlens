import os
import json
import requests
import asyncio
import time
from groq import Groq
from exa_py import Exa

# Configuration
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")
EXA_API_KEY = os.environ.get("EXA_API_KEY")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

# Load Sources
try:
    with open("sources.json", "r") as f:
        SOURCES = json.load(f)
except:
    SOURCES = {"blacklisted": [], "trusted": [], "satire": []}

class TruthLensEngine:
    def __init__(self, client: Groq, exa: Exa):
        self.client = client
        self.exa = exa
        self.claims = []
        self.evidence = {}

    async def is_claim_checkable(self, text):
        if not self.client: return True
        system_prompt = """
        You are a Checkability Filter.
        Analyze the text and answer ONLY 'YES' or 'NO'.
        Criteria for YES:
        1. It contains a factual claim about real-world events, people, history, or science.
        2. It is not a hypothetical question ("What if...").
        3. It is not a subjective opinion ("I like...").
        4. It is not creative fiction/sci-fi.
        """
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Is this a checkable factual claim? '{text}'"}
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.0
            )
            ans = completion.choices[0].message.content.strip().upper()
            return "YES" in ans
        except:
            return True

    async def extract_claims(self, text):
        if not self.client: return [text]
        system_prompt = """
        You are an expert Claim Extractor.
        Your goal is to convert raw text into "ATOMIC CHECKABLE CLAIMS".
        RULES:
        1. Decontextualize: Replace pronouns with entity names.
        2. Atomicity: Split complex sentences into individual facts.
        3. Specificity: Include dates, locations, details.
        4. Ignore: Opinions, questions, greetings.
        5. TRANSLATION: Translate non-English input to English claims.
        Return JSON: {"claims": ["string"]}
        """
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            data = json.loads(completion.choices[0].message.content)
            return data.get("claims", [text])
        except:
            return [text]

    def check_credibility(self, url):
        if not url: return None
        for domain in SOURCES.get("blacklisted", []):
            if domain in url:
                return {"score": 10, "verdict": "High Risk Source", "reasoning": f"Domain '{domain}' is flagged as unreliable."}
        for domain in SOURCES.get("satire", []):
            if domain in url:
                return {"score": 0, "verdict": "Satire", "reasoning": f"Domain '{domain}' is a known satire site."}
        return None

    async def check_google_facts(self, claim):
        if not GOOGLE_API_KEY: return None
        try:
            url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
            params = {"query": claim, "key": GOOGLE_API_KEY, "languageCode": "en", "pageSize": 3}
            resp = requests.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                if "claims" in data and data["claims"]:
                    results = []
                    for item in data["claims"]:
                        review = item["claimReview"][0]
                        results.append(f"- [ARCHIVE] {item['claimDate']}: {review['publisher']['site']} rated it '{review.get('textualRating', 'Unknown')}'")
                    return "\n".join(results)
        except: pass
        return None

    async def search_tavily(self, claim):
        if not TAVILY_API_KEY: return "Tavily Key Missing."
        try:
            url = "https://api.tavily.com/search"
            payload = {"api_key": TAVILY_API_KEY, "query": claim, "search_depth": "advanced", "include_answer": True, "max_results": 5}
            resp = requests.post(url, json=payload)
            if resp.status_code == 200:
                data = resp.json()
                context = f"Tavily Summary: {data.get('answer', '')}\n\n" if data.get("answer") else ""
                for result in data.get("results", []):
                    context += f"- [LIVE NEWS] ({result.get('published_date', 'Unknown')}) {result['url']}: {result['content']}\n"
                return context
        except: pass
        return "Error getting live news."

    async def search_exa(self, claim):
        if not EXA_API_KEY: return "Exa Key Missing."
        try:
            result = self.exa.search(query=claim, type="auto", num_results=3, contents={"text": {"max_characters": 1000}})
            context = ""
            for res in result.results:
                context += f"- [EXA DEEP SEARCH] ({getattr(res, 'published_date', 'Unknown')}) {res.url}: {res.text[:300]}...\n"
            return context
        except:
            return "Error getting Exa results."

    async def verify_claim(self, claim, google_context, tavily_context, exa_context):
        if not self.client: return {"score": 50, "verdict": "Error", "reasoning": "No AI Client"}
        system_prompt = """
        You are the "TruthLens Final Judge".
        Verify a claim by weighing ARCHIVED Fact-Checks vs. LIVE News Reports (Tavily) vs. deep search (Exa).
        CRITICAL: New events supersede old fact-checks.
        SCORING: 0-100 (Verified Match to Verified False).
        BHARAT MODE: If relevant to India, provide Hindi translation in reasoning.
        """
        user_prompt = f"CLAIM: {claim}\nEVIDENCE 1: {google_context or 'No Archive Matches'}\nEVIDENCE 2: {tavily_context}\nEVIDENCE 3: {exa_context}"
        try:
            completion = self.client.chat.completions.create(
                messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
                model="llama-3.3-70b-versatile",
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            return json.loads(completion.choices[0].message.content)
        except Exception as e:
            return {"score": 50, "verdict": "Error", "reasoning": str(e)}

    async def run_pipeline(self, text, source_url):
        checkable = await self.is_claim_checkable(text)
        if not checkable:
            return {"score": 0, "verdict": "Uncheckable", "reasoning": "Subjective or non-factual text."}
        
        credibility = self.check_credibility(source_url)
        if credibility: return credibility
        
        self.claims = await self.extract_claims(text)
        if not self.claims: return {"score": 50, "verdict": "Unclear", "reasoning": "No testable claims found."}

        main_claim = self.claims[0]
        google_evidence = await self.check_google_facts(main_claim)
        tavily_evidence = await self.search_tavily(main_claim)
        exa_evidence = await self.search_exa(main_claim)
        
        result = await self.verify_claim(main_claim, google_evidence, tavily_evidence, exa_evidence)
        
        # Logging to live_stream.jsonl (moved to app data or relative path)
        try:
            log_data = {"text": main_claim, "verdict": result.get("verdict"), "score": result.get("score"), "source": source_url, "timestamp": str(int(time.time()))}
            with open("live_stream.jsonl", "a") as f:
                f.write(json.dumps(log_data) + "\n")
        except: pass
        return result

    async def analyze_image(self, image_data):
        try:
            completion = self.client.chat.completions.create(
                model="llama-3.2-11b-vision-preview",
                messages=[{"role": "user", "content": [{"type": "text", "text": "Extract the main claim/headline from this image. Return ONLY the claim text."}, {"type": "image_url", "image_url": {"url": image_data}}]}]
            )
            extracted_claim = completion.choices[0].message.content.strip()
            return await self.run_pipeline(extracted_claim, source_url="Image/Screenshot")
        except Exception as e:
            return {"error": str(e)}

    async def transcribe_audio(self, audio_bytes, filename="temp.wav"):
        try:
            with open(filename, "wb") as f: f.write(audio_bytes)
            with open(filename, "rb") as file:
                return self.client.audio.transcriptions.create(file=(filename, file.read()), model="whisper-large-v3", response_format="text")
        except Exception as e:
            return f"Error: {e}"
        finally:
            if os.path.exists(filename): os.remove(filename)
