const API_URL = "/api/images/";
const ACTIVE_IMAGE_URL = "/api/images/active/";

const uploadForm = document.getElementById("upload-form");
const imageInput = document.getElementById("image-input");
const uploadButton = document.getElementById("upload-button");

const currentImage = document.getElementById("current-image");
const emptyMessage = document.getElementById("empty-message");
const uploadMessage = document.getElementById("upload-message");


function getCSRFToken() {

    return document.querySelector(
        "[name=csrfmiddlewaretoken]"
    ).value;

}


function displayImage(imageData) {

    if (!imageData) {

        currentImage.hidden = true;
        currentImage.removeAttribute("src");

        emptyMessage.hidden = false;

        return;
    }

    currentImage.src = imageData.image_url;

    currentImage.hidden = false;
    emptyMessage.hidden = true;

}


async function loadActiveImage() {

    try {

        const response = await fetch(ACTIVE_IMAGE_URL);

        if (!response.ok) {
            throw new Error("Could not load the active image.");
        }

        const imageData = await response.json();

        displayImage(imageData);

    } catch (error) {

        uploadMessage.textContent = error.message;

    }

}


uploadForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const file = imageInput.files[0];

    if (!file) {

        uploadMessage.textContent = "Please select an image.";

        return;
    }

    if (!file.type.startsWith("image/")) {

        uploadMessage.textContent = "Please select a valid image.";

        return;
    }

    uploadButton.disabled = true;

    uploadMessage.textContent = "Uploading image...";


    const formData = new FormData();

    formData.append("image", file);


    try {

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "X-CSRFToken": getCSRFToken()
            },

            body: formData

        });


        const data = await response.json();


        if (!response.ok) {

            const errorMessage =
                data.image?.[0] || "Image upload failed.";

            throw new Error(errorMessage);

        }


        displayImage(data);

        uploadMessage.textContent =
            "Image uploaded successfully!";

        imageInput.value = "";


    } catch (error) {

        uploadMessage.textContent = error.message;

    } finally {

        uploadButton.disabled = false;

    }

});


loadActiveImage();