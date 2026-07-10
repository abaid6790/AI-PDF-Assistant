console.log("StudyMind AI Loaded");

const uploadForm = document.getElementById("upload-form");

if(uploadForm){

    uploadForm.addEventListener(

        "submit",

        function(){

            const btn = document.getElementById("upload-btn");

            if(btn){

                btn.innerHTML="Uploading...";

                btn.disabled=true;

            }

        }

    );

}