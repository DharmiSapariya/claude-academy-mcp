const sessionLog = [
  {
    "title": "Find the switches",
    "method": "tools/list",
    "params": {},
    "question": "Which tool can change a document?",
    "choices": [
      "read_doc_contents",
      "edit_document"
    ],
    "answer": 1,
    "note": "The tool list carries names, descriptions and input schemas. Look for old_str and new_str in the editor's schema.",
    "result": {
      "tools": [
        {
          "name": "read_doc_contents",
          "description": "Read the contents of a document and return it as a string.",
          "inputSchema": {
            "properties": {
              "doc_id": {
                "description": "Id of the document to read",
                "title": "Doc Id",
                "type": "string"
              }
            },
            "required": [
              "doc_id"
            ],
            "title": "read_documentArguments",
            "type": "object"
          },
          "outputSchema": {
            "properties": {
              "result": {
                "title": "Result",
                "type": "string"
              }
            },
            "required": [
              "result"
            ],
            "title": "read_documentOutput",
            "type": "object"
          },
          "annotations": {
            "readOnlyHint": true
          }
        },
        {
          "name": "edit_document",
          "description": "Edit a document by replacing a string in the documents content with a new string.",
          "inputSchema": {
            "properties": {
              "doc_id": {
                "description": "Id of the document that will be edited",
                "title": "Doc Id",
                "type": "string"
              },
              "old_str": {
                "description": "The text to replace. Must match exactly, including whitespace.",
                "title": "Old Str",
                "type": "string"
              },
              "new_str": {
                "description": "The new text to insert in place of the old text.",
                "title": "New Str",
                "type": "string"
              }
            },
            "required": [
              "doc_id",
              "old_str",
              "new_str"
            ],
            "title": "edit_documentArguments",
            "type": "object"
          },
          "outputSchema": {
            "properties": {
              "result": {
                "title": "Result",
                "type": "string"
              }
            },
            "required": [
              "result"
            ],
            "title": "edit_documentOutput",
            "type": "object"
          },
          "annotations": {
            "readOnlyHint": false,
            "destructiveHint": true,
            "idempotentHint": false
          }
        }
      ]
    }
  },
  {
    "title": "Open the plan",
    "method": "tools/call",
    "params": {
      "name": "read_doc_contents",
      "arguments": {
        "doc_id": "plan.md"
      }
    },
    "question": "What does the reader need?",
    "choices": [
      "A document ID",
      "An absolute file path"
    ],
    "answer": 0,
    "note": "plan.md is a key in the server's in-memory dictionary. Its filename suffix is just part of the key.",
    "result": {
      "content": [
        {
          "type": "text",
          "text": "The plan outlines the steps for the project's implementation."
        }
      ],
      "structuredContent": {
        "result": "The plan outlines the steps for the project's implementation."
      },
      "isError": false
    }
  },
  {
    "title": "Change one word",
    "method": "tools/call",
    "params": {
      "name": "edit_document",
      "arguments": {
        "doc_id": "plan.md",
        "old_str": "implementation",
        "new_str": "delivery"
      }
    },
    "question": "Where will the edit live?",
    "choices": [
      "In a file beside the server",
      "In this server process"
    ],
    "answer": 1,
    "note": "Both handlers use the same dictionary. Keep the session open for the next read. A fresh server starts with the original plan.",
    "result": {
      "content": [
        {
          "type": "text",
          "text": "The plan outlines the steps for the project's delivery."
        }
      ],
      "structuredContent": {
        "result": "The plan outlines the steps for the project's delivery."
      },
      "isError": false
    }
  },
  {
    "title": "Follow the same document",
    "method": "resources/read",
    "params": {
      "uri": "docs://documents/plan.md"
    },
    "question": "Which word will the resource return?",
    "choices": [
      "implementation",
      "delivery"
    ],
    "answer": 1,
    "note": "The URI selects the same entry the tool just edited. Check the MIME type alongside the text.",
    "result": {
      "contents": [
        {
          "uri": "docs://documents/plan.md",
          "mimeType": "text/plain",
          "text": "The plan outlines the steps for the project's delivery."
        }
      ]
    }
  },
  {
    "title": "Browse the shelf",
    "method": "resources/read",
    "params": {
      "uri": "docs://documents"
    },
    "question": "What does the shelf contain?",
    "choices": [
      "Document IDs",
      "Every document's full text"
    ],
    "answer": 0,
    "note": "The direct URI returns a JSON index. The client wrapper decodes that text into a list before the CLI resolves an @mention.",
    "result": {
      "contents": [
        {
          "uri": "docs://documents",
          "mimeType": "application/json",
          "text": "[\n  \"deposition.md\",\n  \"report.pdf\",\n  \"financials.docx\",\n  \"outlook.pdf\",\n  \"plan.md\",\n  \"spec.txt\"\n]"
        }
      ]
    }
  },
  {
    "title": "Unfold a slash command",
    "method": "prompts/get",
    "params": {
      "name": "format",
      "arguments": {
        "doc_id": "plan.md"
      }
    },
    "question": "What comes back from the prompt?",
    "choices": [
      "A formatted plan",
      "Instructions containing the plan ID"
    ],
    "answer": 1,
    "note": "The prompt returns a message. The Claude CLI can pass it to a model, which can then request tools. Fetching it alone leaves the plan as it was.",
    "result": {
      "description": "Rewrites the contents of the document in Markdown format.",
      "messages": [
        {
          "role": "user",
          "content": {
            "type": "text",
            "text": "\nYour goal is to reformat a document to be written with markdown syntax.\n\nThe id of the document you need to reformat is:\n<document_id>\nplan.md\n</document_id>\n\nAdd in headers, bullet points, tables, etc as necessary. Feel free to add in structure.\nUse the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.\n"
          }
        }
      ]
    }
  },
  {
    "title": "Ask for a missing page",
    "method": "tools/call",
    "params": {
      "name": "read_doc_contents",
      "arguments": {
        "doc_id": "missing.md"
      }
    },
    "question": "How does the client recognize this failure?",
    "choices": [
      "An empty document",
      "The tool result sets isError"
    ],
    "answer": 1,
    "note": "The server reports the missing ID in a tool result. You can make another request in the same session.",
    "result": {
      "content": [
        {
          "type": "text",
          "text": "Error executing tool read_doc_contents: Doc with id missing.md not found"
        }
      ],
      "isError": true
    }
  }
];
