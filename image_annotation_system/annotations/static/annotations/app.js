
// =====================================
// 1. DOM Elements
// =====================================

const API_URL = "/api/images/";
const ACTIVE_IMAGE_URL = "/api/images/active/";

const uploadForm = document.getElementById("upload-form");
const imageInput = document.getElementById("image-input");
const uploadButton = document.getElementById("upload-button");

const canvas = document.getElementById("annotation-canvas");
const ctx = canvas.getContext("2d");

const emptyMessage = document.getElementById("empty-message");
const uploadMessage = document.getElementById("upload-message");

const toolButtons = document.querySelectorAll(".tool-button");
const annotationMessage = document.getElementById(
    "annotation-message"
);

// =====================================
// 2. Application State
// =====================================

let currentImage = null;

let currentImageId = null;

let activeTool = "rectangle";

let shapes = [];

let isDrawing = false;

let startPoint = null;

let currentPoint = null;


// =====================================
// 3. CSRF Token
// =====================================

function getCSRFToken() {

    return document.querySelector(
        "[name=csrfmiddlewaretoken]"
    ).value;

}


async function saveAnnotation(imageId, shape) {

    const payload = {
        shape_type: shape.type,
        start_x: shape.startX,
        start_y: shape.startY,
        end_x: shape.endX,
        end_y: shape.endY
    };

    const response = await fetch(
        `/api/images/${imageId}/annotations/`,
        {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken()
            },

            body: JSON.stringify(payload)
        }
    );

    const data = await response.json();

    if (!response.ok) {
        const errorMessage = Object.values(data)
            .flat()
            .join(" ");

        throw new Error(
            errorMessage || "Annotation could not be saved."
        );
    }

    return data;
}


async function loadAnnotations(imageId) {

    const response = await fetch(
        `/api/images/${imageId}/annotations/`
    );

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            "Could not load annotations."
        );
    }

    return data;
}


function mapAnnotationToShape(annotation) {

    return {
        id: annotation.id,
        type: annotation.shape_type,

        startX: annotation.start_x,
        startY: annotation.start_y,

        endX: annotation.end_x,
        endY: annotation.end_y
    };
}



// =====================================
// 4. Enable / Disable Tools
// =====================================

function setToolsEnabled(enabled) {

    toolButtons.forEach(button => {
        button.disabled = !enabled;
    });

}


// =====================================
// 5. Select Drawing Tool
// =====================================

function selectTool(tool) {

    activeTool = tool;

    toolButtons.forEach(button => {

        const isActive = button.dataset.tool === tool;

        button.classList.toggle("active", isActive);

        button.setAttribute(
            "aria-pressed",
            String(isActive)
        );

    });

}


// =====================================
// 6. Display Image on Canvas
// =====================================

function displayImage(imageData) {

    if (!imageData) {

        currentImage = null;

        currentImageId = null;

        shapes = [];

        canvas.hidden = true;

        emptyMessage.hidden = false;

        setToolsEnabled(false);

        return;
    }


    const image = new Image();


    
image.onload = async function () {

    currentImage = image;
    currentImageId = imageData.id;

    canvas.width = image.naturalWidth;
    canvas.height = image.naturalHeight;

    shapes = [];

    isDrawing = false;
    startPoint = null;
    currentPoint = null;

    canvas.hidden = false;
    emptyMessage.hidden = true;

    setToolsEnabled(true);
    selectTool("rectangle");

    redrawCanvas();

    const imageId = currentImageId;

    try {

        const annotations = await loadAnnotations(imageId);

        if (currentImageId !== imageId) {
            return;
        }

        shapes = annotations.map(
            mapAnnotationToShape
        );

        redrawCanvas();

    } catch (error) {

        annotationMessage.textContent =
            "Could not load saved annotations.";

        console.error(error);
    }
};



    image.onerror = function () {

        uploadMessage.textContent =
            "Could not load the image.";

    };


    image.src = imageData.image_url;

}


// =====================================
// 7. Load Active Image from API
// =====================================

async function loadActiveImage() {

    try {

        const response = await fetch(ACTIVE_IMAGE_URL);

        if (!response.ok) {

            throw new Error(
                "Could not load the active image."
            );

        }

        const imageData = await response.json();

        displayImage(imageData);

    } catch (error) {

        uploadMessage.textContent = error.message;

    }

}


// =====================================
// 8. Get Mouse Position on Canvas
// =====================================

function getCanvasPosition(event) {
    const rect = canvas.getBoundingClientRect();

    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;

    const x = (event.clientX - rect.left) * scaleX;
    const y = (event.clientY - rect.top) * scaleY;

    return {
        x: Math.max(0, Math.min(canvas.width, x)),
        y: Math.max(0, Math.min(canvas.height, y))
    };
}

function normalizePoint(point) {
    return {
        x: point.x / canvas.width,
        y: point.y / canvas.height
    };
}

function denormalizeShape(shape) {
    return {
        ...shape,
        startX: shape.startX * canvas.width,
        startY: shape.startY * canvas.height,
        endX: shape.endX * canvas.width,
        endY: shape.endY * canvas.height
    };
}


// =====================================
// 9. Draw a Shape
// =====================================

function drawShape(shape, isPreview = false) {

    ctx.beginPath();

    ctx.strokeStyle = "#ff4d6d";

    ctx.lineWidth = Math.max(
        2,
        Math.min(canvas.width, canvas.height) * 0.003
    );

    ctx.lineCap = "round";

    ctx.lineJoin = "round";

    ctx.setLineDash(isPreview ? [10, 6] : []);


    if (shape.type === "rectangle") {

        const x = Math.min(shape.startX, shape.endX);

        const y = Math.min(shape.startY, shape.endY);

        const width = Math.abs(
            shape.endX - shape.startX
        );

        const height = Math.abs(
            shape.endY - shape.startY
        );

        ctx.strokeRect(x, y, width, height);

    }


    else if (shape.type === "circle") {

        const radius = Math.hypot(
            shape.endX - shape.startX,
            shape.endY - shape.startY
        );

        ctx.arc(
            shape.startX,
            shape.startY,
            radius,
            0,
            Math.PI * 2
        );

        ctx.stroke();

    }


    else if (shape.type === "line") {

        ctx.moveTo(
            shape.startX,
            shape.startY
        );

        ctx.lineTo(
            shape.endX,
            shape.endY
        );

        ctx.stroke();

    }


    ctx.setLineDash([]);

}


// =====================================
// 10. Redraw Everything
// =====================================

function redrawCanvas() {

    if (!currentImage) {
        return;
    }


    ctx.clearRect(
        0,
        0,
        canvas.width,
        canvas.height
    );


    ctx.drawImage(
        currentImage,
        0,
        0,
        canvas.width,
        canvas.height
    );


    shapes.forEach(shape => {
        const pixelShape = denormalizeShape(shape);
        drawShape(pixelShape);
    });


    if (isDrawing && startPoint && currentPoint) {

        const previewShape = {

            type: activeTool,

            startX: startPoint.x,

            startY: startPoint.y,

            endX: currentPoint.x,

            endY: currentPoint.y

        };


        drawShape(previewShape, true);

    }

}


// =====================================
// 11. Start Drawing
// =====================================

canvas.addEventListener("pointerdown", function (event) {

    if (!currentImage || event.button !== 0) {
        return;
    }


    isDrawing = true;

    startPoint = getCanvasPosition(event);

    currentPoint = startPoint;


    canvas.setPointerCapture(event.pointerId);

    redrawCanvas();

});


// =====================================
// 12. Preview While Moving
// =====================================

canvas.addEventListener("pointermove", function (event) {

    if (!isDrawing) {
        return;
    }


    currentPoint = getCanvasPosition(event);

    redrawCanvas();

});


// =====================================
// 13. Finish Drawing
// =====================================

canvas.addEventListener("pointerup", function (event) {

    if (!isDrawing) {
        return;
    }


    currentPoint = getCanvasPosition(event);


    const distance = Math.hypot(
        currentPoint.x - startPoint.x,
        currentPoint.y - startPoint.y
    );

    
if (distance > 1 && currentImageId !== null) {

    const normalizedStart = normalizePoint(startPoint);
    const normalizedEnd = normalizePoint(currentPoint);

    const newShape = {
        type: activeTool,
        startX: normalizedStart.x,
        startY: normalizedStart.y,
        endX: normalizedEnd.x,
        endY: normalizedEnd.y
    };

    const imageId = currentImageId;

    annotationMessage.textContent = "Saving annotation...";

    saveAnnotation(imageId, newShape)
        .then(() => {

            if (currentImageId === imageId) {
                shapes.push(newShape);
                redrawCanvas();
            }

            annotationMessage.textContent =
                "Annotation saved successfully!";
        })
        .catch(error => {

            annotationMessage.textContent = error.message;
            redrawCanvas();
        });
    }

    isDrawing = false;

    startPoint = null;

    currentPoint = null;


    redrawCanvas();

});


// =====================================
// 14. Cancel Drawing
// =====================================

canvas.addEventListener("pointercancel", function () {

    isDrawing = false;

    startPoint = null;

    currentPoint = null;

    redrawCanvas();

});


// =====================================
// 15. Tool Button Events
// =====================================

toolButtons.forEach(button => {

    button.addEventListener("click", function () {

        selectTool(button.dataset.tool);

    });

});


// =====================================
// 16. Upload Image
// =====================================

uploadForm.addEventListener("submit", async function (event) {

    event.preventDefault();


    const file = imageInput.files[0];


    if (!file) {

        uploadMessage.textContent =
            "Please select an image.";

        return;

    }


    if (!file.type.startsWith("image/")) {

        uploadMessage.textContent =
            "Please select a valid image.";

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


// =====================================
// 17. Initialize Application
// =====================================

loadActiveImage();
