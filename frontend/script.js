
const API_BASE_URL = "https://xeq02nwgh9.execute-api.ap-south-1.amazonaws.com";

const bookContainer = document.getElementById("bookContainer");
const searchInput = document.getElementById("searchInput");
const searchButton = document.getElementById("searchButton");
const showAllButton = document.getElementById("showAllButton");
const statusMessage = document.getElementById("statusMessage");

// Load all books
async function loadBooks() {
    statusMessage.textContent = "Loading books...";

    try {
        const response = await fetch(`${API_BASE_URL}/books`);

        if (!response.ok) {
            throw new Error("Unable to retrieve books");
        }

        const data = await response.json();

        displayBooks(data.books);

    } catch (error) {
        console.error("Error:", error);
        statusMessage.textContent =
            "Unable to load books. Please check your API connection.";
        bookContainer.innerHTML = "";
    }
}

// Display books on the website
function displayBooks(books) {
    bookContainer.innerHTML = "";

    if (!books || books.length === 0) {
        statusMessage.textContent = "No books found.";
        return;
    }

    statusMessage.textContent = `${books.length} book(s) available`;

    books.forEach(book => {
        const card = document.createElement("div");
        card.className = "book-card";

        const image = document.createElement("img");
        image.alt = `${book.title} cover`;
        image.src = book.cover_url || "";
        image.onerror = function () {
            this.style.display = "none";
        };

        const title = document.createElement("h3");
        title.textContent = book.title;

        const downloadButton = document.createElement("button");
        downloadButton.className = "download-button";
        downloadButton.textContent = "Download Book";

        downloadButton.addEventListener("click", () => {
            downloadBook(book.id);
        });

        card.appendChild(image);
        card.appendChild(title);
        card.appendChild(downloadButton);

        bookContainer.appendChild(card);
    });
}

// Search books
async function searchBooks() {
    const keyword = searchInput.value.trim();

    if (!keyword) {
        loadBooks();
        return;
    }

    statusMessage.textContent = "Searching books...";

    try {
        const response = await fetch(
            `${API_BASE_URL}/search?keyword=${encodeURIComponent(keyword)}`
        );

        if (!response.ok) {
            throw new Error("Search request failed");
        }

        const data = await response.json();

        displayBooks(data.books);

    } catch (error) {
        console.error("Search error:", error);
        statusMessage.textContent = "Unable to search books.";
    }
}

// Download a book
async function downloadBook(bookId) {
    try {
        statusMessage.textContent = "Preparing your download...";

        const response = await fetch(
            `${API_BASE_URL}/download?book_id=${encodeURIComponent(bookId)}`
        );

        if (!response.ok) {
            throw new Error("Download request failed");
        }

        const data = await response.json();

        if (data.download_url) {
            window.location.href = data.download_url;
            statusMessage.textContent = "Your download is starting...";
        } else {
            throw new Error("Download URL not received");
        }

    } catch (error) {
        console.error("Download error:", error);
        statusMessage.textContent =
            "Unable to download this book. Please try again.";
    }
}

// Button events
searchButton.addEventListener("click", searchBooks);

searchInput.addEventListener("keydown", function (event) {
    if (event.key === "Enter") {
        searchBooks();
    }
});

showAllButton.addEventListener("click", function () {
    searchInput.value = "";
    loadBooks();
});

// Load books when the page opens
loadBooks();