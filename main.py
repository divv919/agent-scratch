from openai.types.chat import ChatCompletionToolParam
import os , json, subprocess




def main():



    
    while True:
            if len(messages) >3:
                print("too long messages, summarizing now")
                messages = summary_agent(messages=messages)
                print()
                print("summarized messages" , messages)
                print()

            user_query = input("Enter query")
            run_agent(user_query=user_query, messages=messages)

if __name__ == "__main__":
    main()