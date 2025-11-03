# STO Domain redirector chatbot backend
Author: Frank William Hammond Espinosa; email: frank.hammond@fueib.org

This repository contains the code the backend of a chatbot that
- redirects users to one domain of information out of a given set,
- includes exact URLs for these domains (to be configured in a JSON), and
- answers in the same language as the user, including the URLs.

Keep in mind that this is a repository only for the backend; there will be nothing related to the webpage or visual display here.

## API

The backend exposes two endpoints:

+ "/generate_session_id": this should be accessed via a GET request with no parameters.

    The server generates an ID that encodes the timestamp of the request and hashes it with its own private key (not exposed to the front-end). It returns the generated ID as a string. Said IDs expire in an hour's time.

Currently, this endpoint has a rate limiting of 10 requests per hour.

+ "/chat": this should be accessed via a POST request. 

    - The header of the request should include the fields:

        + "session_id" (str): an ID generated via the "/generate_session_id" endpoint. An expired ID will result in an error.
        + (optional) "browser_lang" (str): the language in which the browser of the user is configured. Can be either a two-letter code ("en", "es", "ca") or the full name of the language in English, in any capitalization ("ENGLISH", "Spanish", "catalan"). Currently, languages other than English, Spanish or Catalan are unsupported and will be ignored.

    - The body of the request should include the following fields
        + "chat" (ChatMessage[]): a potentially empty (this may the case for the first message) array of messages in the conversation between the user and the chatbot. A maximum of 100 messages are allowed; conversations longer than that will return an error. Each ChatMessage should include the following fields:
            + "role" (str): either "agent" for the chatbot or "user" for the user. Any value different than those will result in an error.
            + "content" (str): the content of the message itself. Currently, a maximum of 7500 characters is allowed per message; if any of the messages is longer than that, the server will return an error.

    If there are no errors, the server responds with an object that has the following fields:
        + "answer" (ChatbotAnswer): the answer of the chatbot for the latest messages. Contains the following fields:
            + "message" (str): the formatted response for the user.
            + "language" (str): the language in which the chatbot tried to answer. This is determined first by examining the text of the user, and in case of ambiguity, and if present, with the provided "browser_lang". Otherwise, it defaults to Catalan. Currently, only English, Spanish and Catalan are supported, and one of these three will be returned.
            + "domain" (str): the domain that the chatbot deemed to be of most interest to the user. This can be either one of the provided domains in the information JSON (source of truth) or "UNKNONW", if the question of the user was completely unrelated to the provided information or the chatbot was unable to find a similar domain.
            + "metrics_log" (LLMCallLog[]): the array of registers for LLM calls required to generate this answer. Currently, only the register corresponding to the first successful attempt for each call is included (so error reinsertions or retries are not accounted for). Each register (i.e. LLMCallLog) contains the fields:
                + "model" (str): the LLM model used.
                + "provider" (str): the provider.
                + "latency_ms" (float): how much time the provider took to answer.
                + "token_usage" (TokenUsage): how many tokens were consumed in this call. Contains the fields "input" (int) and "output" (int).

Currently, this endpoint has a rate limiting of 5 requests per minute.

The rest of this markdown file is intended to serve as a documentation for the codebase.

## How it works

### Endpoints
The project uses fastAPI to expose its endpoints. As is natural, most "data container" classes are implemented with Pydantic models. Concretely, all inputs and outputs for the endpoints are implemented in the standard way using Pydantic.

### Error reinsertion, retrying and fallbacks
Handling errors from API calls is necessary for any software that performs them, but in this case it is a core part of the algorithm for processing information with LLMs. For reasons that will be explained later, errors directly related to the text generation are common and must be dealt with. An effective technique for this, in addition to retrying, is sending them to the model as part of the prompt, so that it can look at them and hopefully not make the same mistake twice.

Reinsertion is achieved via *tenacity* and a utility provided by the Mirascope framework (*collect_errors*), which is to be used in tandem with *tenacity* and simply adds any errors it catches to an array "*errors*", specified as a keyword argument to the LLM call. Then, these errors are added to the system prompt in the *format_prompt* method of [this source file](src/sto_chatbot/conversation/prompts/prompt_manipulation.py).

### Conversational logic
The logic followed for computing the response is implemented in the method *answer* of [this source file](src/sto_chatbot/conversation/core.py). A discussion and justification of the implementation is now presented.

+ First, a call is made to try to determine the language in which the user answered, and another to determine the domain that is most likely to be of interest. These two calls each return a value of an enum, and not an arbitrary string. This detail has the key benefit of ensuring that the answer is not "out-of-domain", i.e. the chatbot cannot hallucinate information. However, it also dictates many aspects of the implementation and has a few drawbacks:

    - In order to achieve this, some sort of structured output is needed from the model. Most providers nowadays support a "JSON mode" whereby they guarantee that the the response from their API is either a BadRequest error or valid JSON. This presents two subproblems, both of which are greatly mitigated by error reinsertion:

        + The error occurs with relatively high frequency (in the 10% ballpark). Sometimes the model will forget to use a key and return something like '{"ENGLISH"}' instead of '{"lang":"ENGLISH"}'.

        + The response might still be valid JSON but one that does not conform to the desired schema (e.g. returns '{"language":"ENGLISH"}' in the previous example). This could be mitigated by sending the desired openAPI JSON schema to the provider, sometimes in a "json_schema" field or similar. However, not all providers or models support this, so it was not used for this implementation. If, in the future, the support for this practice becomes widespread and works properly, its usage should be considered as a choice.
    
    - Error reinsertion and retries in general multiply latency by the total number of attempts. An unconstrained model that can format the answer freely would probably have a lower latency, but would also likely hallucinate information often; this is the price to pay for correctness. Another slight benefits are that the amount of output tokens consumed is limited, and that the system as a whole is much less prone to prompt injection attacks.

+ Then, the determined language and domain are used to find any relevant URLs (dashboard links, currently) via a simple hashmap, and to format the final answer. Another LLM call is used for this final formatting.

### Running the code and testing it in development

This codebase is managed using `uv`, so everything should be run with it during development. For instance, run the endpoints with `uv run fastapi dev src/sto_chatbot/__init__.py`, or do a quick manual test with `uv run sto-chatbot`. Make sure credentials are included in a `.env` file before executing it. This file is not tracked by Git for security reasons (don't remove it from `.gitignore`!).

There is also a relatively small test suite, which does consume API tokens when used. Run it with `uv run pytest`, or with `uv run pytest -n auto` for parallel execution.

#### Providers and credentials
Currently, the default provider is `groq`, and `azure` is a fallback one. Configuring Azure was particularly challenging with the chosen framework Mirascope. For this reason, only `gpt-5-mini` is supported with the azure provider, although the Azure resource could probably be configured to work with more than one model.
