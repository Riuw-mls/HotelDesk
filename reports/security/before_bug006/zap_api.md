# ZAP Scanning Report

ZAP by [Checkmarx](https://checkmarx.com/).


## Summary of Alerts

| Risk Level | Number of Alerts |
| --- | --- |
| High | 0 |
| Medium | 0 |
| Low | 2 |
| Informational | 8 |




## Insights

| Level | Reason | Site | Description | Statistic |
| --- | --- | --- | --- | --- |
| Medium | Exceeded High | http://host.docker.internal:8003 | Percentage of responses with status code 4xx | 99 % |
| Low | Warning |  | ZAP warnings logged - see the zap.log file for details | 15    |
| Info | Informational | http://host.docker.internal:8003 | Percentage of responses with status code 2xx | 2 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with content type application/json | 100 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with method DELETE | 6 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with method GET | 60 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with method PATCH | 12 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with method POST | 19 % |
| Info | Informational | http://host.docker.internal:8003 | Percentage of endpoints with method PUT | 1 % |
| Info | Informational | http://host.docker.internal:8003 | Count of total endpoints | 133    |







## Alerts

| Name | Risk Level | Number of Instances |
| --- | --- | --- |
| A Server Error response code was returned by the server | Low | 1 |
| Cross-Origin-Resource-Policy Header Missing or Invalid | Low | Systemic |
| A Client Error response code was returned by the server | Informational | 128 |
| Authentication Request Identified | Informational | 2 |
| Non-Storable Content | Informational | 5 |
| Sec-Fetch-Dest Header is Missing | Informational | 5 |
| Sec-Fetch-Mode Header is Missing | Informational | 5 |
| Sec-Fetch-Site Header is Missing | Informational | 5 |
| Sec-Fetch-User Header is Missing | Informational | 5 |
| Storable and Cacheable Content | Informational | Systemic |




## Alert Detail



### [ A Server Error response code was returned by the server ](https://www.zaproxy.org/docs/alerts/100000/)



##### Low (High)

### Description

A response code of 500 was returned by the server.
This may indicate that the application is failing to handle unexpected input correctly.
Raised by the 'Alert on HTTP Response Code Error' script

* URL: http://host.docker.internal:8003/api/hotels/8344676290098970843
  * Node Name: `http://host.docker.internal:8003/api/hotels/8344676290098970843`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `500`
  * Other Info: ``


Instances: 1

### Solution



### Reference



#### CWE Id: [ 388 ](https://cwe.mitre.org/data/definitions/388.html)


#### WASC Id: 20

#### Source ID: 4

### [ Cross-Origin-Resource-Policy Header Missing or Invalid ](https://www.zaproxy.org/docs/alerts/90004/)



##### Low (Medium)

### Description

Cross-Origin-Resource-Policy header is an opt-in header designed to counter side-channels attacks like Spectre. Resource should be specifically set as shareable amongst different origins.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: `same-site`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: `same-site`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/health
  * Node Name: `http://host.docker.internal:8003/api/health`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: `same-site`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/featured
  * Node Name: `http://host.docker.internal:8003/api/hotels/featured`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: `same-site`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: `Cross-Origin-Resource-Policy`
  * Attack: ``
  * Evidence: `same-site`
  * Other Info: ``

Instances: Systemic


### Solution

Ensure that the application/web server sets the Cross-Origin-Resource-Policy header appropriately, and that it sets the Cross-Origin-Resource-Policy header to 'same-origin' for all web pages.
'same-site' is considered as less secured and should be avoided.
If resources must be shared, set the header to 'cross-origin'.
If possible, ensure that the end user uses a standards-compliant and modern web browser that supports the Cross-Origin-Resource-Policy header (https://caniuse.com/mdn-http_headers_cross-origin-resource-policy).

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cross-Origin-Embedder-Policy)


#### CWE Id: [ 693 ](https://cwe.mitre.org/data/definitions/693.html)


#### WASC Id: 14

#### Source ID: 3

### [ A Client Error response code was returned by the server ](https://www.zaproxy.org/docs/alerts/100000/)



##### Informational (High)

### Description

A response code of 422 was returned by the server.
This may indicate that the application is failing to handle unexpected input correctly.
Raised by the 'Alert on HTTP Response Code Error' script

* URL: http://host.docker.internal:8003/api/admin/hotels/10
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/10`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/10/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/reviews/10
  * Node Name: `http://host.docker.internal:8003/api/admin/reviews/10`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/reviews/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/reviews/10/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/10
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/10`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/10/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/10
  * Node Name: `http://host.docker.internal:8003/api/favorites/10`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/10/
  * Node Name: `http://host.docker.internal:8003/api/favorites/10/`
  * Method: `DELETE`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/6118404354220479366
  * Node Name: `http://host.docker.internal:8003/6118404354220479366`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api
  * Node Name: `http://host.docker.internal:8003/api`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/
  * Node Name: `http://host.docker.internal:8003/api/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/5880246417397560133
  * Node Name: `http://host.docker.internal:8003/api/5880246417397560133`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin
  * Node Name: `http://host.docker.internal:8003/api/admin`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/
  * Node Name: `http://host.docker.internal:8003/api/admin/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/8307871463882321888
  * Node Name: `http://host.docker.internal:8003/api/admin/8307871463882321888`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/audit-logs
  * Node Name: `http://host.docker.internal:8003/api/admin/audit-logs`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/audit-logs%3Faction=&limit=100
  * Node Name: `http://host.docker.internal:8003/api/admin/audit-logs (action,limit)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/audit-logs/
  * Node Name: `http://host.docker.internal:8003/api/admin/audit-logs/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings%3Fstatus=&limit=200
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings (limit,status)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10/530133459355262221
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10/530133459355262221`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10/actuator/health
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10/actuator/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/193331806609514080
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/193331806609514080`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/8988986543310452695
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/8988986543310452695`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/occupancy
  * Node Name: `http://host.docker.internal:8003/api/admin/occupancy`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/occupancy%3Fdays=30
  * Node Name: `http://host.docker.internal:8003/api/admin/occupancy (days)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/occupancy/
  * Node Name: `http://host.docker.internal:8003/api/admin/occupancy/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/revenue
  * Node Name: `http://host.docker.internal:8003/api/admin/revenue`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/revenue-summary
  * Node Name: `http://host.docker.internal:8003/api/admin/revenue-summary`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/revenue-summary/
  * Node Name: `http://host.docker.internal:8003/api/admin/revenue-summary/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/revenue/
  * Node Name: `http://host.docker.internal:8003/api/admin/revenue/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/reviews
  * Node Name: `http://host.docker.internal:8003/api/admin/reviews`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/reviews/
  * Node Name: `http://host.docker.internal:8003/api/admin/reviews/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/reviews/1673349161102621553
  * Node Name: `http://host.docker.internal:8003/api/admin/reviews/1673349161102621553`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/7802068554759563113
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/7802068554759563113`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/stats
  * Node Name: `http://host.docker.internal:8003/api/admin/stats`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/stats/
  * Node Name: `http://host.docker.internal:8003/api/admin/stats/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/users
  * Node Name: `http://host.docker.internal:8003/api/admin/users`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/users/
  * Node Name: `http://host.docker.internal:8003/api/admin/users/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/users/6865318576604832292
  * Node Name: `http://host.docker.internal:8003/api/admin/users/6865318576604832292`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth
  * Node Name: `http://host.docker.internal:8003/api/auth`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/
  * Node Name: `http://host.docker.internal:8003/api/auth/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/6280344774445653636
  * Node Name: `http://host.docker.internal:8003/api/auth/6280344774445653636`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/me
  * Node Name: `http://host.docker.internal:8003/api/auth/me`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/me/
  * Node Name: `http://host.docker.internal:8003/api/auth/me/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings
  * Node Name: `http://host.docker.internal:8003/api/bookings`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings%3Fscope=all
  * Node Name: `http://host.docker.internal:8003/api/bookings (scope)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/
  * Node Name: `http://host.docker.internal:8003/api/bookings/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10
  * Node Name: `http://host.docker.internal:8003/api/bookings/10`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/3492479247038253503
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/3492479247038253503`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/confirmation.pdf
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/confirmation.pdf`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/confirmation.pdf/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/confirmation.pdf/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/payments
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/payments`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/payments/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/payments/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/5393113679367691648
  * Node Name: `http://host.docker.internal:8003/api/bookings/5393113679367691648`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites
  * Node Name: `http://host.docker.internal:8003/api/favorites`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/
  * Node Name: `http://host.docker.internal:8003/api/favorites/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/7011322902403336811
  * Node Name: `http://host.docker.internal:8003/api/favorites/7011322902403336811`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/4164094661812656741
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/4164094661812656741`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/availability
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/availability`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/availability%3Fcheck_in=check_in&check_out=check_out&guests=1
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/availability (check_in,check_out,guests)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/availability/
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/availability/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users
  * Node Name: `http://host.docker.internal:8003/api/users`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/
  * Node Name: `http://host.docker.internal:8003/api/users/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/3999094150151340100
  * Node Name: `http://host.docker.internal:8003/api/users/3999094150151340100`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me
  * Node Name: `http://host.docker.internal:8003/api/users/me`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me/
  * Node Name: `http://host.docker.internal:8003/api/users/me/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `405`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me/7775046203158203472
  * Node Name: `http://host.docker.internal:8003/api/users/me/7775046203158203472`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me/reviews
  * Node Name: `http://host.docker.internal:8003/api/users/me/reviews`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me/reviews/
  * Node Name: `http://host.docker.internal:8003/api/users/me/reviews/`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10/status
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10/status ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/bookings/10/status/
  * Node Name: `http://host.docker.internal:8003/api/admin/bookings/10/status/ ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/10
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/10 ()({"name":ZAP,"stars":10,"address":688 Zaproxy Ridge,"is_featured":true,"is_active":true,"breakfast_included":true})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/10/ ()({"name":ZAP,"stars":10,"address":688 Zaproxy Ridge,"is_featured":true,"is_active":true,"breakfast_included":true})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/10
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/10 ()({price_per_night,capacity,is_active})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/10/ ()({price_per_night,capacity,is_active})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/users/10
  * Node Name: `http://host.docker.internal:8003/api/admin/users/10 ()({role,is_active})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/users/10/
  * Node Name: `http://host.docker.internal:8003/api/admin/users/10/ ()({role,is_active})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me
  * Node Name: `http://host.docker.internal:8003/api/users/me ()({full_name,phone,preferred_language})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/users/me/
  * Node Name: `http://host.docker.internal:8003/api/users/me/ ()({full_name,phone,preferred_language})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/computeMetadata/v1/
  * Node Name: `http://host.docker.internal:8003/computeMetadata/v1/ ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/latest/meta-data/
  * Node Name: `http://host.docker.internal:8003/latest/meta-data/ ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/metadata/instance
  * Node Name: `http://host.docker.internal:8003/metadata/instance ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/metadata/v1
  * Node Name: `http://host.docker.internal:8003/metadata/v1 ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/opc/v1/instance/
  * Node Name: `http://host.docker.internal:8003/opc/v1/instance/ ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/opc/v2/instance/
  * Node Name: `http://host.docker.internal:8003/opc/v2/instance/ ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/openstack/latest/meta_data.json
  * Node Name: `http://host.docker.internal:8003/openstack/latest/meta_data.json ()({status})`
  * Method: `PATCH`
  * Parameter: ``
  * Attack: ``
  * Evidence: `404`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels ()({city_id,name,stars,address,description_kk,description_ru,description_en,house_rules,breakfast_included,art_style,is_featured,amenity_codes:[]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/hotels/
  * Node Name: `http://host.docker.internal:8003/api/admin/hotels/ ()({city_id,name,stars,address,description_kk,description_ru,description_en,house_rules,breakfast_included,art_style,is_featured,amenity_codes:[]})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms ()({hotel_id,room_type_code,number,capacity,price_per_night,size_m2,bed})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/admin/rooms/
  * Node Name: `http://host.docker.internal:8003/api/admin/rooms/ ()({hotel_id,room_type_code,number,capacity,price_per_night,size_m2,bed})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/login
  * Node Name: `http://host.docker.internal:8003/api/auth/login ()({email,password})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/login
  * Node Name: `http://host.docker.internal:8003/api/auth/login ()({email,password})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/login
  * Node Name: `http://host.docker.internal:8003/api/auth/login ()({email,password})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `429`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/login/
  * Node Name: `http://host.docker.internal:8003/api/auth/login/ ()({email,password})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `429`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/logout
  * Node Name: `http://host.docker.internal:8003/api/auth/logout`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/logout/
  * Node Name: `http://host.docker.internal:8003/api/auth/logout/`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/register
  * Node Name: `http://host.docker.internal:8003/api/auth/register ()({email,password,full_name,phone,preferred_language})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/register/
  * Node Name: `http://host.docker.internal:8003/api/auth/register/ ()({email,password,full_name,phone,preferred_language})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/token
  * Node Name: `http://host.docker.internal:8003/api/auth/token ()(client_id,client_secret,grant_type,password,scope,username)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/token/
  * Node Name: `http://host.docker.internal:8003/api/auth/token/ ()(client_id,client_secret,grant_type,password,scope,username)`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/verify-email
  * Node Name: `http://host.docker.internal:8003/api/auth/verify-email ()({token})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `400`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/verify-email
  * Node Name: `http://host.docker.internal:8003/api/auth/verify-email ()({token})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/verify-email/
  * Node Name: `http://host.docker.internal:8003/api/auth/verify-email/ ()({token})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings
  * Node Name: `http://host.docker.internal:8003/api/bookings ()({room_id,check_in,check_out,guests,promo_code,special_requests})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/
  * Node Name: `http://host.docker.internal:8003/api/bookings/ ()({room_id,check_in,check_out,guests,promo_code,special_requests})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/cancel
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/cancel`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/cancel/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/cancel/`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/pay
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/pay ()({scenario})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/pay/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/pay/ ()({scenario})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/quote
  * Node Name: `http://host.docker.internal:8003/api/bookings/quote ()({room_id,check_in,check_out,guests,promo_code})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/quote/
  * Node Name: `http://host.docker.internal:8003/api/bookings/quote/ ()({room_id,check_in,check_out,guests,promo_code})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/10
  * Node Name: `http://host.docker.internal:8003/api/favorites/10`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/favorites/10/
  * Node Name: `http://host.docker.internal:8003/api/favorites/10/`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/reviews
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/reviews ()({rating,comment})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/reviews/
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/reviews/ ()({rating,comment})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10
  * Node Name: `http://host.docker.internal:8003/api/bookings/10 ()({check_in,check_out,guests,special_requests})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/10/
  * Node Name: `http://host.docker.internal:8003/api/bookings/10/ ()({check_in,check_out,guests,special_requests})`
  * Method: `PUT`
  * Parameter: ``
  * Attack: ``
  * Evidence: `401`
  * Other Info: ``


Instances: 128

### Solution



### Reference



#### CWE Id: [ 388 ](https://cwe.mitre.org/data/definitions/388.html)


#### WASC Id: 20

#### Source ID: 4

### [ Authentication Request Identified ](https://www.zaproxy.org/docs/alerts/10111/)



##### Informational (High)

### Description

The given request has been identified as an authentication request. The 'Other Info' field contains a set of key=value lines which identify any relevant fields. If the request is in a context which has an Authentication Method set to "Auto-Detect" then this rule will change the authentication to match the request identified.

* URL: http://host.docker.internal:8003/api/auth/token
  * Node Name: `http://host.docker.internal:8003/api/auth/token ()(client_id,client_secret,grant_type,password,scope,username)`
  * Method: `POST`
  * Parameter: `username`
  * Attack: ``
  * Evidence: `password`
  * Other Info: `userParam=username
userValue=username
passwordParam=password`
* URL: http://host.docker.internal:8003/api/auth/login
  * Node Name: `http://host.docker.internal:8003/api/auth/login ()({email,password})`
  * Method: `POST`
  * Parameter: `email`
  * Attack: ``
  * Evidence: `password`
  * Other Info: `userParam=email
userValue=zaproxy@example.com
passwordParam=password`


Instances: 2

### Solution

This is an informational alert rather than a vulnerability and so there is nothing to fix.

### Reference


* [ https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/ ](https://www.zaproxy.org/docs/desktop/addons/authentication-helper/auth-req-id/)



#### Source ID: 3

### [ Non-Storable Content ](https://www.zaproxy.org/docs/alerts/10049/)



##### Informational (Medium)

### Description

The response contents are not storable by caching components such as proxy servers. If the response does not contain sensitive, personal or user-specific information, it may benefit from being stored and cached, to improve performance.

* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10/availability%3Fcheck_in=check_in&check_out=check_out&guests=1
  * Node Name: `http://host.docker.internal:8003/api/hotels/10/availability (check_in,check_out,guests)`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: `422`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/auth/register
  * Node Name: `http://host.docker.internal:8003/api/auth/register ()({email,password,full_name,phone,preferred_language})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/bookings/quote
  * Node Name: `http://host.docker.internal:8003/api/bookings/quote ()({room_id,check_in,check_out,guests,promo_code})`
  * Method: `POST`
  * Parameter: ``
  * Attack: ``
  * Evidence: `no-store`
  * Other Info: ``


Instances: 5

### Solution

The content may be marked as storable by ensuring that the following conditions are satisfied:
The request method must be understood by the cache and defined as being cacheable ("GET", "HEAD", and "POST" are currently defined as cacheable)
The response status code must be understood by the cache (one of the 1XX, 2XX, 3XX, 4XX, or 5XX response classes are generally understood)
The "no-store" cache directive must not appear in the request or response header fields
For caching by "shared" caches such as "proxy" caches, the "private" response directive must not appear in the response
For caching by "shared" caches such as "proxy" caches, the "Authorization" header field must not appear in the request, unless the response explicitly allows it (using one of the "must-revalidate", "public", or "s-maxage" Cache-Control response directives)
In addition to the conditions above, at least one of the following conditions must also be satisfied by the response:
It must contain an "Expires" header field
It must contain a "max-age" response directive
For "shared" caches such as "proxy" caches, it must contain a "s-maxage" response directive
It must contain a "Cache Control Extension" that allows it to be cached
It must have a status code that is defined as cacheable by default (200, 203, 204, 206, 300, 301, 404, 405, 410, 414, 501).

### Reference


* [ https://datatracker.ietf.org/doc/html/rfc7234 ](https://datatracker.ietf.org/doc/html/rfc7234)
* [ https://datatracker.ietf.org/doc/html/rfc7231 ](https://datatracker.ietf.org/doc/html/rfc7231)
* [ https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html ](https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html)


#### CWE Id: [ 524 ](https://cwe.mitre.org/data/definitions/524.html)


#### WASC Id: 13

#### Source ID: 3

### [ Sec-Fetch-Dest Header is Missing ](https://www.zaproxy.org/docs/alerts/90005/)



##### Informational (High)

### Description

Specifies how and where the data would be used. For instance, if the value is audio, then the requested resource must be audio data and not any other type of resource.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Dest`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Dest`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Dest`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Dest`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Dest`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``


Instances: 5

### Solution

Ensure that Sec-Fetch-Dest header is included in request headers.

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Dest ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Dest)


#### CWE Id: [ 352 ](https://cwe.mitre.org/data/definitions/352.html)


#### WASC Id: 9

#### Source ID: 3

### [ Sec-Fetch-Mode Header is Missing ](https://www.zaproxy.org/docs/alerts/90005/)



##### Informational (High)

### Description

Allows to differentiate between requests for navigating between HTML pages and requests for loading resources like images, audio etc.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Mode`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Mode`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Mode`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Mode`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Mode`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``


Instances: 5

### Solution

Ensure that Sec-Fetch-Mode header is included in request headers.

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Mode ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Mode)


#### CWE Id: [ 352 ](https://cwe.mitre.org/data/definitions/352.html)


#### WASC Id: 9

#### Source ID: 3

### [ Sec-Fetch-Site Header is Missing ](https://www.zaproxy.org/docs/alerts/90005/)



##### Informational (High)

### Description

Specifies the relationship between request initiator's origin and target's origin.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Site`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Site`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Site`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Site`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: `Sec-Fetch-Site`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``


Instances: 5

### Solution

Ensure that Sec-Fetch-Site header is included in request headers.

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site)


#### CWE Id: [ 352 ](https://cwe.mitre.org/data/definitions/352.html)


#### WASC Id: 9

#### Source ID: 3

### [ Sec-Fetch-User Header is Missing ](https://www.zaproxy.org/docs/alerts/90005/)



##### Informational (High)

### Description

Specifies if a navigation request was initiated by a user.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-User`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: `Sec-Fetch-User`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels%3Fcity=East%2520Romaineburgh&q=&min_price=&max_price=&stars=&min_rating=&room_type=&breakfast=&wifi=&parking=&pool=&check_in=&check_out=&guests=1&available_only=false&sort=popularity&page=1&page_size=12
  * Node Name: `http://host.docker.internal:8003/api/hotels (available_only,breakfast,check_in,check_out,city,guests,max_price,min_price,min_rating,page,page_size,parking,pool,q,room_type,sort,stars,wifi)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-User`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/hotels/10%3Fcheck_in=&check_out=
  * Node Name: `http://host.docker.internal:8003/api/hotels/10 (check_in,check_out)`
  * Method: `GET`
  * Parameter: `Sec-Fetch-User`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: `Sec-Fetch-User`
  * Attack: ``
  * Evidence: ``
  * Other Info: ``


Instances: 5

### Solution

Ensure that Sec-Fetch-User header is included in user initiated requests.

### Reference


* [ https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-User ](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-User)


#### CWE Id: [ 352 ](https://cwe.mitre.org/data/definitions/352.html)


#### WASC Id: 9

#### Source ID: 3

### [ Storable and Cacheable Content ](https://www.zaproxy.org/docs/alerts/10049/)



##### Informational (Medium)

### Description

The response contents are storable by caching components such as proxy servers, and may be retrieved directly from the cache, rather than from the origin server by the caching servers, in response to similar requests from other users. If the response data is sensitive, personal or user-specific, this may result in sensitive information being leaked. In some cases, this may even result in a user gaining complete control of the session of another user, depending on the configuration of the caching components in use in their environment. This is primarily an issue where "shared" caching servers such as "proxy" caches are configured on the local network. This configuration is typically found in corporate or educational environments, for instance.

* URL: http://host.docker.internal:8003/api/amenities
  * Node Name: `http://host.docker.internal:8003/api/amenities`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: `In the absence of an explicitly specified caching lifetime directive in the response, a liberal lifetime heuristic of 1 year was assumed. This is permitted by rfc7234.`
* URL: http://host.docker.internal:8003/api/cities
  * Node Name: `http://host.docker.internal:8003/api/cities`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: `In the absence of an explicitly specified caching lifetime directive in the response, a liberal lifetime heuristic of 1 year was assumed. This is permitted by rfc7234.`
* URL: http://host.docker.internal:8003/api/health
  * Node Name: `http://host.docker.internal:8003/api/health`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: `In the absence of an explicitly specified caching lifetime directive in the response, a liberal lifetime heuristic of 1 year was assumed. This is permitted by rfc7234.`
* URL: http://host.docker.internal:8003/api/hotels/featured
  * Node Name: `http://host.docker.internal:8003/api/hotels/featured`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: `In the absence of an explicitly specified caching lifetime directive in the response, a liberal lifetime heuristic of 1 year was assumed. This is permitted by rfc7234.`
* URL: http://host.docker.internal:8003/api/room-types
  * Node Name: `http://host.docker.internal:8003/api/room-types`
  * Method: `GET`
  * Parameter: ``
  * Attack: ``
  * Evidence: ``
  * Other Info: `In the absence of an explicitly specified caching lifetime directive in the response, a liberal lifetime heuristic of 1 year was assumed. This is permitted by rfc7234.`

Instances: Systemic


### Solution

Validate that the response does not contain sensitive, personal or user-specific information. If it does, consider the use of the following HTTP response headers, to limit, or prevent the content being stored and retrieved from the cache by another user:
Cache-Control: no-cache, no-store, must-revalidate, private
Pragma: no-cache
Expires: 0
This configuration directs both HTTP 1.0 and HTTP 1.1 compliant caching servers to not store the response, and to not retrieve the response (without validation) from the cache, in response to a similar request.

### Reference


* [ https://datatracker.ietf.org/doc/html/rfc7234 ](https://datatracker.ietf.org/doc/html/rfc7234)
* [ https://datatracker.ietf.org/doc/html/rfc7231 ](https://datatracker.ietf.org/doc/html/rfc7231)
* [ https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html ](https://www.w3.org/Protocols/rfc2616/rfc2616-sec13.html)


#### CWE Id: [ 524 ](https://cwe.mitre.org/data/definitions/524.html)


#### WASC Id: 13

#### Source ID: 3


