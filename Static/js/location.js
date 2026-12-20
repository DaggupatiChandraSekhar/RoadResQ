/* =================================
   ROADRESQ - GPS LOCATION
================================= */

function getCurrentLocation() {

    return new Promise((resolve, reject) => {

        if (!navigator.geolocation) {
            reject(new Error("GPS is not supported."));
            return;
        }

        navigator.geolocation.getCurrentPosition(

            position => {

                const location = {
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy_m: position.coords.accuracy,
                    timestamp_ms: Date.now()
                };

                document.getElementById("latitude").textContent =
                    location.latitude.toFixed(6);

                document.getElementById("longitude").textContent =
                    location.longitude.toFixed(6);

                console.log("GPS Location:", location);

                resolve(location);
            },

            error => {
                reject(error);
            },

            {
                enableHighAccuracy: true,
                timeout: 15000,
                maximumAge: 0
            }
        );

    });
}