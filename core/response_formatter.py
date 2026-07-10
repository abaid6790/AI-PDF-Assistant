class ResponseFormatter:

    @staticmethod
    def clean(response):

        if response is None:
            return "No response generated."

        response = response.strip()

        return response