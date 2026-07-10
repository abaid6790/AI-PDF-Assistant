class RetrievalFilter:
    """
    Filters retrieved chunks before sending to Gemini.
    """

    @staticmethod
    def filter(results, threshold, max_chunks):

        filtered = []

        seen = set()

        for item in results:

            # Ignore weak matches
            if item["score"] < threshold:
                continue

            text = item["text"].strip()

            # Remove duplicate chunks
            if text in seen:
                continue

            seen.add(text)

            filtered.append(item)

            if len(filtered) >= max_chunks:
                break

        return filtered