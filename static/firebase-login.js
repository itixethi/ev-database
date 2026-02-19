"use strict";

// import firebase//
import { initializeApp } from "https://www.gstatic.com/firebasejs/9.22.2/firebase-app.js";
import {
  getAuth,
  createUserWithEmailAndPassword,
  signInWithEmailAndPassword,
  signOut,
} from "https://www.gstatic.com/firebasejs/9.22.2/firebase-auth.js";

// your web app's Firebase configuration
const firebaseConfig = {
  apiKey: "YOUR_API_KEY",
  authDomain: "YOUR_PROJECT.firebaseapp.com",
  projectId: "YOUR_PROJECT_ID",
  storageBucket: "YOUR_PROJECT.appspot.com",
  messagingSenderId: "YOUR_SENDER_ID",
  appId: "YOUR_APP_ID"
};

window.addEventListener("load", function () {
  const app = initializeApp(firebaseConfig);
  const auth = getAuth(app);
  updateUI(document.cookie, auth);

  const signUpBtn = document.getElementById("sign-up");
  const loginBtn = document.getElementById("login");
  const signOutBtn = document.getElementById("sign-out");

  // signup of a new user to firebase
  if (signUpBtn) {
    signUpBtn.addEventListener("click", function () {
      const email = document.getElementById("email").value;
      const password = document.getElementById("password").value;

      createUserWithEmailAndPassword(auth, email, password)
        .then((userCredential) => {
          // we have created a user
          const user = userCredential.user;

          //get the id token for the user who just logged in and force a redirect to /
          user.getIdToken().then((token) => {
            document.cookie = "token=" + token + ";path=/;SameSite=Strict";
            window.location = "/";
          });
        })
        .catch((error) => {
          // issue with signup that we will drop to console
          console.log(error.code + error.message);
        });
    });
  }

  // login of a user to firebase
  if (loginBtn) {
    loginBtn.addEventListener("click", function () {
      const email = document.getElementById("email").value;
      const password = document.getElementById("password").value;

      signInWithEmailAndPassword(auth, email, password)
        .then((userCredential) => {
          // we have a signed in user
          const user = userCredential.user;
          console.log("logged in");
          //get the id token for the user who just logged in and force a redirect to/
          user.getIdToken().then((token) => {
            document.cookie = "token=" + token + ";path=/;SameSite=Strict";
            window.location = "/";
          });
        })
        .catch((error) => {
          //issue with signup that will drop to console
          console.log(error.code + error.message);
        });
    });
  }

  //signout from firebase
  if (signOutBtn) {
    signOutBtn.addEventListener("click", function () {
      signOut(auth).then((output) => {
        // remove the Id token for the user and force a redirect to /
        document.cookie = "token=;path=/;SameSite=Strict";
        window.location = "/";
      });
    });
  }

  if (document.getElementById("delete-ev")) {
    document
      .getElementById("delete-ev")
      .addEventListener("click", function (event) {
        const ev_name = event.target.getAttribute("data-ev-name");
        const url = `/delete-ev/`;
        console.log(url);
        fetch(url, {
          method: "post",
          body: { ev_name },
          headers: {
            "Content-Type": "application/json",
          },
        })
          .then((response) => {
            if (!response.ok) {
              throw new Error("Network response was not ok");
            }
            location.reload();
          })
          .catch((error) => {
            console.error(
              "There has been a problem with your fetch operation:",
              error,
            );
          });
      });
  }

  document.querySelectorAll('.delete-link').forEach(item => {
    item.addEventListener('click', function(e) {
      e.preventDefault();
      const evName = this.getAttribute('data-ev-name');
      const form = document.createElement('form');
      form.method = 'post';
      form.action = '/delete-ev';
      const hiddenField = document.createElement('input');
      hiddenField.type = 'hidden';
      hiddenField.name = 'ev_name';
      hiddenField.value = evName;
      form.appendChild(hiddenField);
      document.body.appendChild(form);
      form.submit();
    });
  }); 

  //function that will update the UI for the user depending of if they are logged in or not by checking the user is not null
  function updateUI(cookie, auth) {
    var token = parseCookieToken(cookie);
    var isValidUser = auth.currentUser !== null && token.length > 0;

    const loginBox = document.getElementById("login-box");
    const signOutButton = document.getElementById("sign-out");

    // if a user is logged in then disable the email, password, signup and login UI elements and shopw the sign out botton and vice versa\
    if (isValidUser) {
      if (loginBox) loginBox.hidden = true;
      if (signOutButton) signOutButton.hidden = false;
    } else {
      if (loginBox) loginBox.hidden = false;
      if (signOutButton) signOutButton.hidden = true;
    }
  }

  //function that will take the and will return the value associated with it to the caller
  function parseCookieToken(cookie) {
    //split the cookie out on the basis of the semi colon
    var strings = cookie.split(";");

    //go through each of the strings
    for (let i = 0; i < strings.length; i++) {
      // split the string based on the = sign. if the LHS? is token then return the RHS immediately
      var temp = strings[i].split("=");
      if (temp[0] == "token") return temp[1];
    }

    //if we got to this point then the token wasn't in the cookie so return the empty string
    return "";
  }
});