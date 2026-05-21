## Week 3 Reflection

1. **What was the most confusing thing about Python compared to JavaScript?**
   * **Key Difference (Dictionaries vs. Objects)**: In JavaScript, objects and hash maps are practically the same; you can access properties using dot notation (`book.title`) or bracket notation (`book["title"]`) interchangeably. In Python, they are strictly separated. You access dictionary keys via brackets (`book["title"]`) and class instance attributes via dot notation (`book.title`).
   * **Syntax & Scopes**: Python uses indentation instead of curly braces `{}` to define code blocks, uses `None` instead of `null`, and requires capitalizing booleans (`True`/`False` instead of `true`/`false`).
   * **Scope & Globals**: Needing the `global next_id` keyword in Python to rebind a global variable inside a function is a unique concept compared to JavaScript's lexical closures.

2. **What does an HTTP status code tell you? Give one example.**
   * An HTTP status code is a standardized 3-digit number sent by the server to inform the client of the outcome of their request (success, redirection, client error, or server error).
   * **Example**: 
     * `201 Created`: Tells the client the request succeeded and a new resource (like a book) was successfully created.
     * `404 Not Found`: Tells the client that the requested resource (e.g., a book with a specific ID) does not exist on the server.
     * `422 Unprocessable Entity`: Tells the client the data format was correct, but it failed validation rules (e.g., trying to set a rating on a book that hasn't been read yet).

3. **What was the difference between a path parameter and a query parameter?**
   * **Path Parameter**: Part of the resource's unique path (URL) used to identify a **specific resource**. It is typically mandatory.
     * *Example*: `GET /books/5` (where `5` is the path parameter `{book_id}`).
   * **Query Parameter**: Appended after a `?` in the URL, used to **filter, sort, or paginate** resources. It is typically optional.
     * *Example*: `GET /books?status=reading` (where `status` is a query parameter).

4. **What would happen to all the data if you restarted the server right now? Why is that a problem, and what will we use to fix it?**
   * **What happens**: All books in the database would be permanently lost. This is because the data is currently stored in-memory using a global Python list (`books_db = []`), which lives in the server process's RAM.
   * **Why it's a problem**: Real-world applications require data to persist. If a server crashes, reboots, or scales down, users should not lose their accounts or data.
   * **How we fix it**: In future weeks, we will transition away from in-memory lists and use a **Relational Database** (like SQLite or PostgreSQL) combined with an ORM (like SQLModel or SQLAlchemy) to write data permanently to non-volatile disk storage.
