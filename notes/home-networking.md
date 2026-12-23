# Home networking

## Router setup
Log in to the router at 192.168.1.1 and change the admin password first. Turn off WPS, since the PIN mode is easy to guess. Keep the firmware updated every few months.

## Wi-Fi tips
Use the 5 GHz band for laptops in the same room as the router and 2.4 GHz for smart plugs and anything far away. Pick channels 1, 6 or 11 on 2.4 GHz so neighbours overlap less. A guest network keeps visitors off the machines that share files.

## DNS
If pages load slowly, try setting the router's DNS to 1.1.1.1 or 9.9.9.9. Run `nslookup example.com` to check that a name resolves. A pihole on a spare Raspberry Pi can block ads for the whole house.
