# ANSWER:

Our implementation uses two communication methods, both specified in the lab's slides: HTTP requests and a shared Docker volume. Rather than sending an image through an HTTP request between containers, we send the file's name, with both of them already having access to the image through the /data volume. We went with this method for container communication due to its simplicity over using queues, while queues are better for handling larger workloads, it would require additional components that we simply don't have the time or patience to add.
