import os, argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("GEMINI_API_KEY not found")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions], system_instruction=system_prompt
            )
        )
        if response.usage_metadata == None:
            raise RuntimeError("usage_metadata == None")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: ${response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: ${response.usage_metadata.candidates_token_count}")
        
        for candidate in response.candidates:
            messages.append(candidate.content)

        if response.function_calls:
            function_results = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
                if not function_call_result.parts:
                    raise Exception("function call parts is empty")
                if not function_call_result.parts[0].function_response:
                    raise Exception("function_call_result.parts[0].function_response is None")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception(".parts[0].function_response.response is None")
                function_results.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
             
                print(f"calling function {function_call.name}")
            messages.append(types.Content(role="user", parts=function_results))

        else:
            print(response.text)
            return
    print('No final answer, sorry')   

if __name__ == "__main__":
    main()
