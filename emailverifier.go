package main

import (
	"fmt"
	"log"
	"net"
	"os"
	"strings"
)

func main() {
	// Check if domain is provided as command-line argument
	if len(os.Args) < 2 {
		log.Fatal("Please provide a domain as a command-line argument")
	}
	
	domain := strings.TrimSpace(os.Args[1])
	checkDomain(domain)
}
	
func checkDomain(domain string) {
	var hasMX, hasSPF, hasDMARC bool
	var spfRecord, dmarcRecord string

	mxRecords, err := net.LookupMX(domain)
	if err != nil {
		log.Printf("Error in mxRecords and error %v: ", err)
	}
	if len(mxRecords) > 0 {
		hasMX = true
	}

	txtRecords, err := net.LookupTXT(domain)
	if err != nil {
		log.Printf("Error in txtRecords and error %v: ", err)
	}
	for _, record := range txtRecords {
		if strings.HasPrefix(record, "v=spf1") {
			hasSPF = true
			spfRecord = record
			break
		}
	}
	
	dmarcRecords, err := net.LookupTXT("_dmarc." + domain)
	if err != nil {
		log.Printf("Error in dmarcRecords and error %v: ", err)
	}
	for _, record := range dmarcRecords {
		if strings.HasPrefix(record, "v=DMARC1") {
			hasDMARC = true
			dmarcRecord = record
			break
		}
	}
	
	// Output in CSV format for easy parsing
	fmt.Printf("%v,%v,%v,%v,%v,%v", domain, hasMX, hasSPF, hasDMARC, spfRecord, dmarcRecord)
}
