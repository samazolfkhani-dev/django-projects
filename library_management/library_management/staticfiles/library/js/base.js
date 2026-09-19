(function () {

"use strict";


/*
  =========================================
  MESSAGE SYSTEM
  =========================================
 */

function getMessageContainer() {

    return document.getElementById(
        "messages-container"
    );

}


window.removeMessage = function (message) {

    if (!message) {
        return;
    }

    if (
        message.dataset.removing === "true"
    ) {
        return;
    }

    message.dataset.removing = "true";

    message.style.animation =
        "messageFadeOut 0.3s ease forwards";


    window.setTimeout(function () {

        message.remove();

    }, 300);

};


window.closeMessage = function (button) {

    if (!button) {
        return;
    }

    const message =
        button.closest(".message-toast");

    window.removeMessage(message);

};


window.showMessage = function (
    message,
    type = "info"
) {

    const container =
        getMessageContainer();

    if (!container) {
        return;
    }


    const toast =
        document.createElement("div");

    toast.className =
        "message-toast message-" + type;

    toast.setAttribute(
        "role",
        "alert"
    );


    let icon = "•";


    if (type === "success") {
        icon = "✓";
    }

    if (type === "error") {
        icon = "!";
    }

    if (type === "warning") {
        icon = "!";
    }

    if (type === "info") {
        icon = "i";
    }


    const iconElement =
        document.createElement("div");

    iconElement.className =
        "message-icon";

    iconElement.textContent =
        icon;


    const textElement =
        document.createElement("div");

    textElement.className =
        "message-text";

    textElement.textContent =
        message;


    const closeButton =
        document.createElement("button");

    closeButton.type = "button";

    closeButton.className =
        "message-close";

    closeButton.setAttribute(
        "aria-label",
        "Close message"
    );

    closeButton.textContent = "×";


    closeButton.addEventListener(
        "click",
        function () {

            window.removeMessage(toast);

        }
    );


    const progress =
        document.createElement("div");

    progress.className =
        "message-progress";


    toast.appendChild(iconElement);

    toast.appendChild(textElement);

    toast.appendChild(closeButton);

    toast.appendChild(progress);


    container.appendChild(toast);


    window.setTimeout(
        function () {

            window.removeMessage(toast);

        },
        5000
    );

};


function initializeMessages() {

    const messages =
        document.querySelectorAll(
            ".message-toast"
        );


    messages.forEach(function (message) {

        window.setTimeout(
            function () {

                window.removeMessage(
                    message
                );

            },
            5000
        );

    });

}


/*
  =========================================
  DROPDOWN ACCESSIBILITY
  =========================================
 */

function initializeDropdowns() {

    const dropdowns =
        document.querySelectorAll(
            ".nav-dropdown"
        );


    dropdowns.forEach(function (dropdown) {

        const button =
            dropdown.querySelector(
                ".nav-dropdown-button"
            );

        if (!button) {
            return;
        }


        button.addEventListener(
            "click",
            function (event) {

                event.preventDefault();

                const isOpen =
                    dropdown.classList.contains(
                        "is-open"
                    );


                document
                    .querySelectorAll(
                        ".nav-dropdown.is-open"
                    )
                    .forEach(function (item) {

                        item.classList.remove(
                            "is-open"
                        );

                    });


                if (!isOpen) {

                    dropdown.classList.add(

"is-open"
                    );

                }

            }
        );

    });


    document.addEventListener(
        "click",
        function (event) {

            if (
                !event.target.closest(
                    ".nav-dropdown"
                )
            ) {

                document
                    .querySelectorAll(
                        ".nav-dropdown.is-open"
                    )
                    .forEach(function (dropdown) {

                        dropdown.classList.remove(
                            "is-open"
                        );

                    });

            }

        }
    );

}


/*
  =========================================
  INITIALIZATION
  =========================================
 */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        initializeMessages();

        initializeDropdowns();

    }
);

})();